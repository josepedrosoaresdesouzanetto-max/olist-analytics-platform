"""Order-grain counterexample and BI contracts. No external services required."""

import csv
import json
import re
from pathlib import Path

import duckdb


def compare_totals(db: duckdb.DuckDBPyConnection) -> dict[str, str]:
    """Keep delivered orders even if payment data is missing."""
    naive, actual, baseline = db.execute("""
        WITH delivered AS (
            SELECT order_id FROM stg_orders WHERE order_status = 'delivered'
        )
        SELECT
            (SELECT sum(i.price) FROM delivered o
             LEFT JOIN stg_order_items i USING (order_id)
             LEFT JOIN stg_payments p USING (order_id)),
            (SELECT sum(item_value) FROM fact_orders WHERE is_delivered),
            (SELECT sum(i.price) FROM delivered o JOIN stg_order_items i USING (order_id))
    """).fetchone()
    if actual != baseline:
        raise ValueError("Order-grain GMV disagrees with independent item sum")
    return {"direct_join": str(naive), "order_grain": str(actual), "overstatement": str(naive - actual)}


def validate_imports(root: Path, directory: Path) -> int:
    """Compare every CSV header to the column order expected by Power Query."""
    queries = {p.stem: p for p in (root / "powerbi/queries").glob("*.pq")}
    exports = {p.stem: p for p in directory.glob("*.csv")}
    if not exports or exports.keys() != queries.keys():
        raise ValueError(f"Power Query / CSV mismatch: {sorted(exports.keys() ^ queries.keys())}")
    for name, path in exports.items():
        with path.open(encoding="utf-8-sig", newline="") as handle:
            header = next(csv.reader(handle), [])
        query = queries[name].read_text(encoding="utf-8")
        columns = re.findall(r'\{"([^"]+)"\s*,', query)
        if not header or header != columns or f'"{name}.csv"' not in query:
            raise ValueError(f"Power Query header mismatch for {name}")
    return len(exports)


def inspect_snapshot(root: Path) -> dict:
    pointer = json.loads((root / "data/processed/latest.json").read_text(encoding="utf-8"))
    directory = root / "data/processed" / pointer["run_id"]
    if (
        directory.resolve().parent != (root / "data/processed").resolve()
        or root / pointer["path"] != directory
    ):
        raise ValueError("Invalid snapshot path")
    with duckdb.connect(str(root / "database/analytics.duckdb"), read_only=True) as db:
        if not db.execute("SELECT 1 FROM mart_data_quality WHERE run_id=?", [pointer["run_id"]]).fetchone():
            raise ValueError("The database and the exported snapshot refer to different runs")
        return {"imports": validate_imports(root, directory), **compare_totals(db)}
