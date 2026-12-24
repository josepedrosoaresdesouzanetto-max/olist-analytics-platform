import json
import shutil
from pathlib import Path

import duckdb
import pytest

from olist.evidence import compare_totals, inspect_snapshot, validate_imports
from olist.pipeline import run


def test_demo_and_import_contracts(sample_root):
    run(sample_root, offline=True)
    source = Path(__file__).resolve().parents[2] / "powerbi/queries"
    queries = sample_root / "powerbi/queries"
    shutil.copytree(source, queries)
    report = inspect_snapshot(sample_root)
    assert report["imports"] == 33
    assert report["order_grain"] == "350.00"
    assert report["direct_join"] == "500.00"
    assert report["overstatement"] == "150.00"
    (queries / "fact_orders.pq").write_text("wrong mapping", encoding="utf-8")
    with pytest.raises(ValueError, match="fact_orders"):
        inspect_snapshot(sample_root)


def test_inconsistent_pointer(tmp_path):
    pointer = tmp_path / "data/processed/latest.json"
    pointer.parent.mkdir(parents=True)
    pointer.write_text(json.dumps({"run_id": "abc", "path": "data/processed/other"}))
    with pytest.raises(ValueError, match="snapshot path"):
        inspect_snapshot(tmp_path)


def test_missing_exports(tmp_path):
    with pytest.raises(ValueError, match="CSV mismatch"):
        validate_imports(tmp_path, tmp_path)


def test_detect_financial_drift(sample_root):
    run(sample_root, offline=True)
    with duckdb.connect(str(sample_root / "database/analytics.duckdb")) as db:
        db.execute("UPDATE fact_orders SET item_value=item_value+0.01 WHERE is_delivered")
        with pytest.raises(ValueError, match="GMV disagrees"):
            compare_totals(db)
