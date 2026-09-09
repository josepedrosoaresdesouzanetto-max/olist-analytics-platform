"""Declarative quality rules: scoped denominators, severity gates, complete row evidence."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from .config import sql_path


def render_sql(sql: str, config: dict) -> str:
    for key, value in config.items():
        sql = sql.replace("{{" + key + "}}", str(value))
    if "{{" in sql:
        raise ValueError("Unresolved SQL configuration placeholder")
    return sql


def run_checks(connection, root: Path, config: dict, run_id: str) -> list[dict]:
    rules = json.loads((root / "config/quality_checks.json").read_text(encoding="utf-8"))
    output = root / "data/quarantine" / run_id
    output.mkdir(parents=True, exist_ok=True)
    results = []
    connection.execute(
        "CREATE OR REPLACE TABLE data_quality_results(run_id VARCHAR,check_name VARCHAR,table_name VARCHAR,column_name VARCHAR,dimension VARCHAR,severity VARCHAR,records_checked BIGINT,records_failed BIGINT,failure_rate DOUBLE,execution_timestamp TIMESTAMPTZ,description VARCHAR,include_in_score BOOLEAN)"
    )
    connection.execute(
        "CREATE OR REPLACE TABLE data_quality_issues(run_id VARCHAR,check_name VARCHAR,table_name VARCHAR,severity VARCHAR,source_row BIGINT,record_json VARCHAR)"
    )
    for rule in rules:
        table = rule["table_name"]
        eligible = render_sql(rule["eligible"], config)
        predicate = render_sql(rule["predicate"], config)
        checked, failed = connection.execute(
            f"SELECT count(*),count(*) FILTER(WHERE {predicate}) FROM {table} WHERE {eligible}"
        ).fetchone()
        result = {
            "run_id": run_id,
            **{k: rule[k] for k in ["check_name", "table_name", "column_name", "dimension", "severity"]},
            "records_checked": checked,
            "records_failed": failed,
            "failure_rate": failed / checked if checked else None,
            "execution_timestamp": datetime.now(timezone.utc),
            "description": rule["description"],
            "include_in_score": rule["include_in_score"],
        }
        connection.execute(
            "INSERT INTO data_quality_results VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", list(result.values())
        )
        results.append(result)
        if failed:
            logging.warning("%s %s: %d/%d", rule["severity"], rule["check_name"], failed, checked)
            connection.execute(
                f"INSERT INTO data_quality_issues SELECT ?,?,?,?,source_row,to_json(t) FROM {table} t WHERE ({eligible}) AND ({predicate})",
                [run_id, rule["check_name"], table, rule["severity"]],
            )
    connection.execute("""CREATE OR REPLACE TABLE data_quality_summary AS
      SELECT run_id,dimension,count(*) AS checks_executed,sum(records_checked) AS records_checked,
       sum(records_failed) AS records_failed,100*avg(1-failure_rate) AS dimension_score
      FROM data_quality_results WHERE include_in_score AND records_checked>0 GROUP BY 1,2""")
    connection.execute(
        f"COPY data_quality_issues TO '{sql_path(output / 'issues.parquet')}' (FORMAT PARQUET,COMPRESSION ZSTD)"
    )
    (output / "README.md").write_text(
        "# Quarentena de evidências\nRegistros sinalizados são copiados aqui, com regra, severidade e JSON original da staging. Não são removidos das fontes/fatos. O mesmo registro pode falhar em múltiplas regras. Diagnósticos de granularidade legítima ficam fora do score.\n",
        encoding="utf-8",
    )
    report = root / "reports/data_quality/runs" / run_id
    report.mkdir(parents=True, exist_ok=True)
    (report / "results.json").write_text(
        json.dumps(results, default=str, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if any(r["severity"] == "CRITICAL" and r["records_failed"] for r in results):
        raise ValueError(
            "Critical data quality gate failed; analytical transaction will roll back. See quarantine and per-run quality report."
        )
    return results
