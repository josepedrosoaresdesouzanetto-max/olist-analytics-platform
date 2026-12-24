"""Audit the delivered warehouse, BI contracts, links and Git hygiene without printing secrets."""

import argparse
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import duckdb
from openpyxl import load_workbook
from olist.ingestion import verify_manifest


def audit(root: Path) -> dict:
    checks = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})

    verify_manifest(root)
    record("immutable_raw", True, "All nine files match the source manifest SHA-256 hashes")
    pointer = json.loads((root / "data/processed/latest.json").read_text(encoding="utf-8"))
    export = root / pointer["path"]
    with duckdb.connect(str(root / "database/analytics.duckdb"), read_only=True) as connection:
        schema = json.loads((export / "schema.json").read_text(encoding="utf-8"))
        for table, columns in schema.items():
            names = [r[0] for r in connection.execute(f"DESCRIBE {table}").fetchall()]
            record("schema_" + table, names == [c["column"] for c in columns], f"{len(columns)} columns")
            escaped = (export / (table + ".parquet")).as_posix().replace("'", "''")
            counts = connection.execute(
                f"SELECT (SELECT count(*) FROM {table}), (SELECT count(*) FROM read_parquet('{escaped}'))"
            ).fetchone()
            record("export_rows_" + table, counts[0] == counts[1], str(counts))
            if table != "data_quality_issues":
                query = root / "powerbi/queries" / (table + ".pq")
                text = query.read_text(encoding="utf-8")
                fields = re.findall(r'\{"([^"]+)"\s*,', text)
                record(
                    "powerquery_" + table,
                    fields == names,
                    "M type mapping matches exported columns; native M execution remains external",
                )
        relationships = json.loads((root / "powerbi/relationships.json").read_text(encoding="utf-8"))
        for rel in relationships:
            parent, pk, child, fk = (rel[k] for k in ("one_table", "one_column", "many_table", "many_column"))
            unique = connection.execute(f"SELECT count(*)=count(DISTINCT {pk}) FROM {parent}").fetchone()[0]
            orphans = connection.execute(
                f"SELECT count(*) FROM {child} c WHERE NOT EXISTS (SELECT 1 FROM {parent} p WHERE p.{pk}=c.{fk})"
            ).fetchone()[0]
            record(
                f"relationship_{parent}_{child}",
                unique and orphans == 0 and rel["filter_direction"] == "single",
                f"Unique parent, {orphans} orphans",
            )
        dax = (root / "powerbi/dax_measures.md").read_text(encoding="utf-8")
        unknown = [
            (table, col)
            for table, col in re.findall(
                r"\b((?:dim|fact|mart|analysis|data_quality|pipeline)_\w+)\[([^\]]+)\]", dax
            )
            if table not in schema or col not in {c["column"] for c in schema[table]}
        ]
        record(
            "dax_columns", not unknown, f"{len(unknown)} unresolved column references; static validation only"
        )
        issue_count = connection.execute("SELECT count(*) FROM data_quality_issues").fetchone()[0]
        failures = connection.execute("SELECT sum(records_failed) FROM data_quality_results").fetchone()[0]
        record(
            "quarantine_complete",
            issue_count == failures,
            f"{issue_count} rule-row observations, not unique source records",
        )
        status = connection.execute(
            "SELECT status FROM pipeline_runs WHERE run_id=?", [pointer["run_id"]]
        ).fetchone()[0]
        record("latest_run_committed", status.startswith("SUCCESS"), status)
        for mart in ["mart_sales", "mart_sellers", "mart_executive"]:
            comparison = connection.execute(
                f"SELECT (SELECT sum(gmv) FROM {mart})=(SELECT sum(item_value) FROM fact_orders WHERE is_delivered)"
            ).fetchone()[0]
            record("gmv_" + mart, comparison, "Exact DECIMAL equality with order-grain delivered GMV")
        coverage = connection.execute(
            "SELECT count(*),count(*) FILTER(WHERE NOT baseline_coverage_sufficient),count(*) FILTER(WHERE NOT baseline_coverage_sufficient AND attainment_scenario IS NOT NULL) FROM mart_targets"
        ).fetchone()
        record(
            "scenario_coverage",
            coverage == (60, 5, 0),
            f"Rows / rejected baselines / invalid attainments: {coverage}",
        )
    workbook = load_workbook(root / "data/external/metas_comerciais.xlsx", read_only=True, data_only=True)
    metadata = dict(
        workbook["scenario_metadata"].iter_rows(min_row=2, max_row=9, max_col=2, values_only=True)
    )
    record(
        "synthetic_label",
        metadata.get("real_olist_target") is False
        and metadata.get("source_type") == "SYNTHETIC_BUSINESS_TARGET",
        "Excel metadata explicitly excludes real Olist targets",
    )
    workbook.close()
    reconciliation = json.loads(
        (root / "reports/data_quality/reconciliation.json").read_text(encoding="utf-8")
    )
    record(
        "independent_controls",
        len(reconciliation) == 10 and all(r["passed"] for r in reconciliation),
        "10 CSV/Decimal versus DuckDB controls",
    )
    notebook = json.loads((root / "notebooks/exploratory_analysis.ipynb").read_text(encoding="utf-8"))
    cells = [cell for cell in notebook["cells"] if cell["cell_type"] == "code"]
    record(
        "executed_notebook",
        len(cells) == 10
        and all(cell["execution_count"] for cell in cells)
        and not any(output["output_type"] == "error" for cell in cells for output in cell["outputs"]),
        "10 code cells with execution counts and no errors",
    )
    suite = ET.parse(root / "reports/tests.xml").getroot().find("testsuite")
    record(
        "pytest",
        int(suite.attrib["failures"]) == 0 and int(suite.attrib["errors"]) == 0,
        f"{suite.attrib['tests']} tests, {suite.attrib['skipped']} skipped, {suite.attrib['time']} seconds",
    )
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    files = [name for name in files if name]
    forbidden = [
        name
        for name in files
        if name.startswith(("data/raw/", "database/", ".venv/", "data/processed/", "data/quarantine/"))
        or name == ".env"
    ]
    record("git_exclusions", not forbidden, f"{len(forbidden)} forbidden paths tracked")
    candidates = [
        ".env",
        ".venv/test",
        "database/test.duckdb",
        "data/raw/olist_orders_dataset.csv",
        "data/processed/example.csv",
    ]
    ignored = subprocess.run(
        ["git", "check-ignore", "--", *candidates],
        cwd=root,
        text=True,
        capture_output=True,
    )
    record(
        "gitignore_contract",
        set(ignored.stdout.splitlines()) == set(candidates),
        "Secrets, raw data, environments and generated database/exports ignored",
    )
    suspect = []
    patterns = [
        r"gh[pousr]_[A-Za-z0-9]{30,}",
        r"github_pat_[A-Za-z0-9_]{40,}",
        r"AKIA[A-Z0-9]{16}",
        r"-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----",
    ]
    for name in files:
        path = root / name
        if path.stat().st_size > 10 * 1024 * 1024:
            suspect.append(name + ": oversized")
        if path.suffix in (".png", ".xlsx"):
            continue
        content = path.read_text(encoding="utf-8", errors="replace")
        if any(re.search(pattern, content) for pattern in patterns):
            suspect.append(name + ": credential pattern")
    record(
        "tracked_file_hygiene",
        not suspect,
        f"{len(files)} tracked files scanned; {len(suspect)} findings; no credential values printed",
    )
    broken = []
    for path in (
        list((root / "docs").glob("*.md")) + list((root / "powerbi").glob("*.md")) + [root / "README.md"]
    ):
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if link.startswith(("https://", "http://", "#")):
                continue
            if not (path.parent / link.split("#")[0]).exists():
                broken.append(str(path.relative_to(root)) + ": " + link)
    record("documentation_links", not broken, f"{len(broken)} broken local links: {broken}")
    result = {
        "run_id": pointer["run_id"],
        "checks_executed": len(checks),
        "checks_failed": sum(not c["passed"] for c in checks),
        "checks": checks,
    }
    (root / "reports/final_audit.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if result["checks_failed"]:
        raise ValueError("Audit failed: " + ", ".join(c["check"] for c in checks if not c["passed"]))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    result = audit(parser.parse_args().root.resolve())
    print(json.dumps({k: v for k, v in result.items() if k != "checks"}, indent=2))
