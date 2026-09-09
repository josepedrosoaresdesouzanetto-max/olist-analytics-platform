"""Recompute historical workbook inputs independently of scenario outcomes."""

import argparse
import json
from pathlib import Path
import duckdb
from olist.api import get_states
from olist.ingestion import verify_manifest
from olist.config import sql_path


def baseline(root: Path) -> list[dict]:
    verify_manifest(root)
    states = get_states(root)
    c = duckdb.connect()
    try:
        c.execute("CREATE TABLE states(state_code VARCHAR,region VARCHAR)")
        c.executemany("INSERT INTO states VALUES (?,?)", [(s["state_code"], s["region"]) for s in states])
        raw = root / "data/raw"
        c.execute(
            f"CREATE VIEW orders AS SELECT * FROM read_csv('{sql_path(raw / 'olist_orders_dataset.csv')}',sample_size=-1)"
        )
        c.execute(
            f"CREATE VIEW customers AS SELECT * FROM read_csv('{sql_path(raw / 'olist_customers_dataset.csv')}',sample_size=-1)"
        )
        c.execute(
            f"CREATE VIEW items AS SELECT order_id,CAST(price AS DECIMAL(18,2)) AS price FROM read_csv('{sql_path(raw / 'olist_order_items_dataset.csv')}',sample_size=-1)"
        )
        rows = c.execute("""SELECT date_trunc('month',o.order_purchase_timestamp)::DATE AS baseline_month,
          s.region,sum(i.price) AS baseline_gmv_brl FROM orders o JOIN customers c USING(customer_id)
          JOIN states s ON s.state_code=c.customer_state JOIN items i USING(order_id)
          WHERE o.order_status='delivered' AND o.order_purchase_timestamp>=DATE '2017-01-01'
          AND o.order_purchase_timestamp<DATE '2018-01-01' GROUP BY 1,2 ORDER BY 1,2""").fetchall()
        if len(rows) != 60:
            raise ValueError("Expected all 12 months x 5 regions in 2017 baseline")
        return [{"baseline_month": str(m), "region": r, "baseline_gmv_brl": str(v)} for m, r, v in rows]
    finally:
        c.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    output = args.root / "data/external/target_baseline.json"
    output.write_text(json.dumps(baseline(args.root), ensure_ascii=False, indent=2), encoding="utf-8")
    print(output)
