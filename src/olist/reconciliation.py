"""Independent controls: Python csv + Decimal, no DuckDB source JOINs."""

import csv
import json
from decimal import Decimal
from pathlib import Path


def records(path: Path):
    with path.open(encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle)


def reconcile(connection, root: Path) -> list[dict]:
    raw = root / "data/raw"
    orders = list(records(raw / "olist_orders_dataset.csv"))
    delivered = {r["order_id"] for r in orders if r["order_status"] == "delivered"}
    items = list(records(raw / "olist_order_items_dataset.csv"))
    payments = list(records(raw / "olist_order_payments_dataset.csv"))
    customers = list(records(raw / "olist_customers_dataset.csv"))
    reviews = list(records(raw / "olist_order_reviews_dataset.csv"))
    expected = {
        "orders": (len(orders), "SELECT count(*) FROM fact_orders"),
        "customers": (len(customers), "SELECT count(*) FROM dim_customer"),
        "unique_customers": (
            len({r["customer_unique_id"] for r in customers}),
            "SELECT count(DISTINCT customer_unique_id) FROM dim_customer",
        ),
        "order_items": (len(items), "SELECT count(*) FROM fact_order_items"),
        "item_value_all_statuses": (
            sum(Decimal(r["price"]) for r in items),
            "SELECT sum(item_value) FROM fact_order_items",
        ),
        "gmv_delivered": (
            sum(Decimal(r["price"]) for r in items if r["order_id"] in delivered),
            "SELECT sum(item_value) FROM fact_orders WHERE is_delivered",
        ),
        "freight_all_statuses": (
            sum(Decimal(r["freight_value"]) for r in items),
            "SELECT sum(freight_value) FROM fact_order_items",
        ),
        "payment_records": (len(payments), "SELECT count(*) FROM fact_payments"),
        "payments": (
            sum(Decimal(r["payment_value"]) for r in payments),
            "SELECT sum(payment_value) FROM fact_payments",
        ),
        "reviews": (len(reviews), "SELECT count(*) FROM fact_reviews"),
    }
    results = []
    for metric, (value, sql) in expected.items():
        actual = connection.execute(sql).fetchone()[0]
        passed = actual == value
        results.append(
            {"metric": metric, "python_raw": str(value), "duckdb_model": str(actual), "passed": passed}
        )
    target = root / "reports/data_quality/reconciliation.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(results, indent=2), encoding="utf-8")
    if not all(r["passed"] for r in results):
        raise ValueError("Independent metric reconciliation failed")
    return results
