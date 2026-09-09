"""Real-data checks run locally after pipeline; intentionally skipped in offline fixture CI."""

import json
from pathlib import Path
import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "database/analytics.duckdb"
pytestmark = pytest.mark.skipif(
    not DB.exists(), reason="Real dataset is not bundled; run pipeline locally first"
)


@pytest.mark.parametrize(
    "table,key",
    [
        ("fact_orders", "order_id"),
        ("fact_order_items", "(order_id,order_item_id)"),
        ("fact_payments", "(order_id,payment_sequential)"),
        ("fact_reviews", "(order_id,review_id)"),
        ("dim_date", "date"),
        ("dim_customer", "customer_id"),
        ("dim_product", "product_id"),
        ("dim_seller", "seller_id"),
        ("dim_geography", "state_code"),
        ("dim_category", "category_key"),
    ],
)
def test_unique_model_grain(table, key):
    with duckdb.connect(str(DB), read_only=True) as c:
        n, unique = c.execute(f"SELECT count(*),count(DISTINCT {key}) FROM {table}").fetchone()
        assert n == unique


def test_real_reconciliation_and_critical_quality():
    rows = json.loads((ROOT / "reports/data_quality/reconciliation.json").read_text())
    assert len(rows) == 10 and all(r["passed"] for r in rows)
    with duckdb.connect(str(DB), read_only=True) as c:
        assert (
            c.execute(
                "SELECT sum(records_failed) FROM data_quality_results WHERE severity='CRITICAL'"
            ).fetchone()[0]
            == 0
        )
        for t in ["mart_sales", "mart_sellers", "mart_executive"]:
            assert (
                c.execute(f"SELECT sum(gmv) FROM {t}").fetchone()[0]
                == c.execute("SELECT sum(item_value) FROM fact_orders WHERE is_delivered").fetchone()[0]
            )


def test_excel_baseline_matches_real_historical_region():
    with duckdb.connect(str(DB), read_only=True) as c:
        assert (
            c.execute("""WITH b AS (
          SELECT date_trunc('month',purchase_date)::DATE AS baseline_month,region,sum(item_value) AS actual_baseline
          FROM fact_orders JOIN dim_geography USING(state_code) WHERE is_delivered AND year(purchase_date)=2017 GROUP BY 1,2)
          SELECT count(*) FROM fact_targets t LEFT JOIN b USING(baseline_month,region)
          WHERE actual_baseline IS NULL OR baseline_gmv_brl<>actual_baseline""").fetchone()[0]
            == 0
        )
