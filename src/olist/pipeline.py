"""Transactional full-refresh warehouse with historical run audit and versioned exports."""

import csv
import json
import logging
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
import duckdb
from .api import get_states
from .config import settings, sql_path
from .excel import read_targets
from .ingestion import verify_manifest
from .quality import render_sql, run_checks
from .reconciliation import reconcile
from .staging import stage


def execute_folder(connection, root: Path, folder: str, config: dict) -> None:
    for path in sorted((root / "sql" / folder).glob("*.sql")):
        connection.execute(render_sql(path.read_text(encoding="utf-8"), config))


def export_tables(connection, root: Path, run_id: str) -> Path:
    directory = root / "data/processed" / run_id
    directory.mkdir(parents=True, exist_ok=True)
    tables = [
        r[0]
        for r in connection.execute("SHOW TABLES").fetchall()
        if r[0].startswith(("dim_", "fact_", "mart_", "analysis_", "data_quality_"))
        or r[0] in ("pipeline_runs", "quality_history")
    ]
    schema = {}
    for table in tables:
        connection.execute(
            f"COPY {table} TO '{sql_path(directory / (table + '.parquet'))}' (FORMAT PARQUET, COMPRESSION ZSTD)"
        )
        # Full quarantine JSON stays in Parquet, avoid giant text import in BI.
        if table != "data_quality_issues":
            connection.execute(
                f"COPY {table} TO '{sql_path(directory / (table + '.csv'))}' (FORMAT CSV,HEADER,DATEFORMAT '%Y-%m-%d',TIMESTAMPFORMAT '%Y-%m-%d %H:%M:%S')"
            )
        schema[table] = [
            {"column": r[0], "type": r[1], "nullable": r[2]}
            for r in connection.execute(f"DESCRIBE {table}").fetchall()
        ]
    (directory / "schema.json").write_text(json.dumps(schema, indent=2), encoding="utf-8")
    return directory


def run(root: Path, offline: bool = False) -> dict:
    config = settings(root)
    run_id = uuid.uuid4().hex
    started = datetime.now(timezone.utc)
    start_clock = time.perf_counter()
    log_dir = root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_dir / f"{run_id}.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(handler)
    logging.getLogger().setLevel(logging.INFO)
    database = root / config["database"]
    database.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(database))
    connection.execute("SET preserve_insertion_order=true")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS pipeline_runs(run_id VARCHAR PRIMARY KEY,started_at TIMESTAMPTZ,finished_at TIMESTAMPTZ,status VARCHAR,rows_processed BIGINT,quality_checks INTEGER,quality_failures INTEGER,duration_seconds DOUBLE,error_message VARCHAR)"
    )
    connection.execute(
        "INSERT INTO pipeline_runs VALUES (?,?,NULL,'RUNNING',0,0,0,NULL,NULL)", [run_id, started]
    )
    transaction = False
    benchmarks = []
    total = 0
    results = []

    def timed(name, function):
        clock = time.perf_counter()
        value = function()
        benchmarks.append(
            {"run_id": run_id, "step": name, "rows": total, "duration_seconds": time.perf_counter() - clock}
        )
        return value

    try:
        logging.info("Pipeline started %s", run_id)
        timed("raw_integrity", lambda: verify_manifest(root))
        states = timed("ibge_reference", lambda: get_states(root, config["api_cache_days"], offline))
        targets = timed("excel_read", lambda: read_targets(root / "data/external/metas_comerciais.xlsx"))
        connection.execute("BEGIN TRANSACTION")
        transaction = True
        connection.execute(
            "CREATE OR REPLACE TABLE ext_states(state_code VARCHAR PRIMARY KEY,state_name VARCHAR,ibge_id INTEGER,region VARCHAR)"
        )
        connection.executemany("INSERT INTO ext_states VALUES (?,?,?,?)", [list(r.values()) for r in states])
        connection.execute(
            "CREATE OR REPLACE TABLE ext_targets(month DATE,region VARCHAR,baseline_month DATE,baseline_gmv_brl DECIMAL(18,2),target_growth_pct DOUBLE,target_gmv_brl DECIMAL(18,2),scenario_type VARCHAR,source_type VARCHAR)"
        )
        connection.executemany("INSERT INTO ext_targets VALUES (?,?,?,?,?,?,?,?)", targets)
        profiles, total = timed("staging", lambda: stage(connection, root))
        benchmarks[-1]["rows"] = total
        report_dir = root / "reports/profiling"
        report_dir.mkdir(parents=True, exist_ok=True)
        (report_dir / "raw_profile.json").write_text(json.dumps(profiles, indent=2), encoding="utf-8")
        connection.execute(
            "CREATE OR REPLACE TABLE raw_profile_summary(table_name VARCHAR,records BIGINT,columns INTEGER,null_cells BIGINT,total_cells BIGINT,exact_duplicate_rows BIGINT)"
        )
        connection.executemany(
            "INSERT INTO raw_profile_summary VALUES (?,?,?,?,?,?)",
            [
                (
                    p["table"],
                    p["rows"],
                    p["column_count"],
                    sum(p["nulls"].values()),
                    p["rows"] * p["column_count"],
                    p["exact_duplicates"],
                )
                for p in profiles
            ],
        )
        timed("intermediate", lambda: execute_folder(connection, root, "intermediate", config))
        results = timed("data_quality", lambda: run_checks(connection, root, config, run_id))
        for folder in ["dimensions", "facts", "marts", "analytics"]:
            timed(folder, lambda folder=folder: execute_folder(connection, root, folder, config))
        timed("metric_reconciliation", lambda: reconcile(connection, root))
        # Cross-mart invariant: category/state allocations may not inflate monetary totals.
        gmv = connection.execute("SELECT sum(item_value) FROM fact_orders WHERE is_delivered").fetchone()[0]
        for table in ["mart_sales", "mart_sellers", "mart_executive"]:
            if connection.execute(f"SELECT sum(gmv) FROM {table}").fetchone()[0] != gmv:
                raise ValueError(f"GMV double counting or row loss in {table}")
        connection.execute("""CREATE OR REPLACE TABLE mart_data_quality AS
         SELECT r.run_id,avg(s.dimension_score) AS data_quality_score,
         (SELECT count(*) FROM data_quality_results) AS checks_executed,
         (SELECT count(*) FROM data_quality_results WHERE records_failed>0) AS checks_failed,
         (SELECT count(*) FROM data_quality_results WHERE severity='CRITICAL' AND records_failed>0) AS critical_checks_failed,
         (SELECT sum(records_failed)::DOUBLE/nullif(sum(records_checked),0) FROM data_quality_results WHERE dimension='completeness') AS completeness_failure_rate,
         (SELECT sum(null_cells)::DOUBLE/sum(total_cells) FROM raw_profile_summary) AS raw_null_rate,
         (SELECT sum(exact_duplicate_rows)::DOUBLE/sum(records) FROM raw_profile_summary) AS raw_duplicate_rate,
         (SELECT sum(records_failed)::DOUBLE/nullif(sum(records_checked),0) FROM data_quality_results WHERE dimension='uniqueness') AS duplicate_key_rate,
         (SELECT dimension_score/100 FROM data_quality_summary WHERE dimension='integrity') AS referential_integrity_score
         FROM pipeline_runs r JOIN data_quality_summary s USING(run_id) GROUP BY 1""")
        connection.execute(
            "CREATE TABLE IF NOT EXISTS quality_history AS SELECT * FROM data_quality_summary WHERE false"
        )
        connection.execute("INSERT INTO quality_history SELECT * FROM data_quality_summary")
        from .reporting import report

        timed("reports", lambda: report(connection, root, profiles, run_id))
        finished = datetime.now(timezone.utc)
        duration = time.perf_counter() - start_clock
        failed = sum(r["records_failed"] > 0 for r in results)
        status = "SUCCESS_WITH_WARNINGS" if failed else "SUCCESS"
        connection.execute(
            "UPDATE pipeline_runs SET finished_at=?,status=?,rows_processed=?,quality_checks=?,quality_failures=?,duration_seconds=? WHERE run_id=?",
            [finished, status, total, len(results), failed, duration, run_id],
        )
        directory = timed("exports", lambda: export_tables(connection, root, run_id))
        connection.execute("COMMIT")
        transaction = False
        pointer = root / "data/processed/latest.json"
        temp = pointer.with_suffix(".tmp")
        temp.write_text(
            json.dumps({"run_id": run_id, "path": directory.relative_to(root).as_posix()}, indent=2),
            encoding="utf-8",
        )
        temp.replace(pointer)
        with (root / "reports/benchmark.csv").open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["run_id", "step", "rows", "duration_seconds"])
            if handle.tell() == 0:
                writer.writeheader()
            writer.writerows(benchmarks)
        result = {
            "run_id": run_id,
            "status": status,
            "raw_rows": total,
            "checks": len(results),
            "checks_failed": failed,
            "duration_seconds": time.perf_counter() - start_clock,
        }
        (root / "reports/last_run.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        logging.info("Pipeline completed: %s", result)
        return result
    except Exception as exc:
        if transaction:
            connection.execute("ROLLBACK")
        connection.execute(
            "UPDATE pipeline_runs SET finished_at=?,status='FAILED',duration_seconds=?,error_message=? WHERE run_id=?",
            [datetime.now(timezone.utc), time.perf_counter() - start_clock, str(exc)[:1000], run_id],
        )
        logging.exception(
            "Pipeline failed; previous committed analytical state preserved where transaction rolled back"
        )
        raise
    finally:
        connection.close()
        logging.getLogger().removeHandler(handler)
        handler.close()
