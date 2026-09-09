import json
import duckdb
import pytest
from olist.pipeline import run
from olist.ingestion import register_source


def test_multichild_join_idempotency_and_sla(sample_root):
    first = run(sample_root, offline=True)
    database = sample_root / "database/analytics.duckdb"
    with duckdb.connect(str(database)) as c:
        assert c.execute(
            "SELECT count(*),sum(item_value),sum(freight_value) FROM fact_orders"
        ).fetchone() == (3, 350, 35)
        assert c.execute("SELECT sum(payment_value) FROM fact_payments").fetchone()[0] == 385
        assert (
            c.execute("SELECT latest_review_score FROM fact_orders ORDER BY order_id LIMIT 1").fetchone()[0]
            == 5
        )
        assert c.execute("SELECT is_late FROM fact_orders ORDER BY order_id LIMIT 1").fetchone()[0] is False
        assert c.execute("SELECT count(*) FROM fact_reviews").fetchone()[0] == 3
        assert c.execute("SELECT count(*) FROM fact_order_sellers").fetchone()[0] == 3
        assert c.execute(
            "SELECT delivery_days,is_late FROM fact_orders WHERE order_status='canceled'"
        ).fetchone() == (None, None)
        assert c.execute("SELECT sum(gmv) FROM mart_sales").fetchone()[0] == 350
        assert (
            c.execute(
                "SELECT records_failed FROM data_quality_results WHERE check_name='financial_reconciliation'"
            ).fetchone()[0]
            == 0
        )
    second = run(sample_root, offline=True)
    with duckdb.connect(str(database)) as c:
        assert c.execute("SELECT count(*),sum(item_value) FROM fact_orders").fetchone() == (3, 350)
        assert c.execute("SELECT count(*) FROM pipeline_runs WHERE status LIKE 'SUCCESS%'").fetchone()[0] == 2
        assert c.execute("SELECT count(DISTINCT run_id) FROM quality_history").fetchone()[0] == 2
    assert first["run_id"] != second["run_id"]
    assert json.loads((sample_root / "data/processed/latest.json").read_text())["run_id"] == second["run_id"]


def test_critical_failure_rolls_back(sample_root):
    good = run(sample_root, offline=True)
    path = sample_root / "data/raw/olist_order_items_dataset.csv"
    lines = path.read_text().splitlines()
    # Deliberately break the synthetic fixture, never real immutable raw.
    path.write_text("\n".join(lines + [lines[1]]) + "\n")
    (sample_root / "data/source_manifest.json").unlink()
    register_source(sample_root, "deliberately corrupt synthetic fixture")
    with pytest.raises(ValueError, match="Critical"):
        run(sample_root, offline=True)
    with duckdb.connect(str(sample_root / "database/analytics.duckdb")) as c:
        assert c.execute("SELECT count(*) FROM fact_order_items").fetchone()[0] == 3
        assert c.execute("SELECT count(*) FROM pipeline_runs WHERE status='FAILED'").fetchone()[0] == 1
    assert json.loads((sample_root / "data/processed/latest.json").read_text())["run_id"] == good["run_id"]
    assert len(list((sample_root / "data/quarantine").glob("*/issues.parquet"))) == 2


@pytest.mark.parametrize(
    "expression",
    [
        "UPDATE stg_reviews SET review_score=6",
        "UPDATE stg_order_items SET price=-1",
        "UPDATE stg_order_items SET product_id='ffffffffffffffffffffffffffffffff'",
        "UPDATE stg_customers SET customer_id=NULL",
        "UPDATE stg_orders SET order_status='new_status'",
    ],
)
def test_quality_gates_catch_corruption(sample_root, expression):
    from olist.config import settings
    from olist.quality import run_checks

    run(sample_root, offline=True)
    with duckdb.connect(str(sample_root / "database/analytics.duckdb")) as c:
        c.execute(expression)
        with pytest.raises(ValueError, match="Critical"):
            run_checks(c, sample_root, settings(sample_root), "corrupt_test")
