import json
from pathlib import Path
import duckdb
import pytest
from olist.api import get_states, validate_states
from olist.excel import read_targets
from olist.ingestion import verify_manifest
from olist.quality import render_sql
from olist.staging import stage


@pytest.mark.parametrize("payload", [None, {}, [], [{}] * 27])
def test_api_rejects_invalid_json(payload):
    with pytest.raises(ValueError):
        validate_states(payload)


def test_api_offline_requires_cache(tmp_path):
    with pytest.raises(RuntimeError, match="cache"):
        get_states(tmp_path, offline=True)


def test_api_cache_is_validated(sample_root):
    assert len(get_states(sample_root, offline=True)) == 27
    path = sample_root / "data/external/ibge_states_response.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["response"][1]["sigla"] = payload["response"][0]["sigla"]
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate"):
        get_states(sample_root, offline=True)


def test_immutable_raw_change_is_rejected(sample_root):
    with (sample_root / "data/raw/olist_orders_dataset.csv").open("a") as handle:
        handle.write("changed")
    with pytest.raises(ValueError, match="modified"):
        verify_manifest(sample_root)


@pytest.mark.parametrize("mode", ["missing", "extra", "empty", "bad_type"])
def test_schema_and_type_drift(sample_root, mode):
    path = sample_root / "data/raw/olist_order_items_dataset.csv"
    content = path.read_text()
    lines = content.splitlines()
    if mode == "missing":
        lines[0] = lines[0].replace(",price", "")
    elif mode == "extra":
        lines[0] += ",unexpected"
    elif mode == "empty":
        lines = lines[:1]
    else:
        lines[1] = lines[1].replace("100.00", "not-money")
    path.write_text("\n".join(lines) + "\n")
    with duckdb.connect() as connection, pytest.raises(ValueError, match="Schema|Empty|Type"):
        stage(connection, sample_root)


def test_excel_historical_targets_reconcile():
    root = Path(__file__).resolve().parents[2]
    rows = read_targets(root / "data/external/metas_comerciais.xlsx")
    baseline = json.loads((root / "data/external/target_baseline.json").read_text(encoding="utf-8"))
    lookup = {(r["baseline_month"], r["region"]): float(r["baseline_gmv_brl"]) for r in baseline}
    assert len(rows) == 60
    for month, region, base_month, base, growth, target, scenario, source in rows:
        assert base == lookup[str(base_month), region]
        assert growth == 0.1
        assert source == "SYNTHETIC_BUSINESS_TARGET"
        assert month.year == base_month.year + 1
        assert scenario == "BASE_GROWTH_10PCT"


def test_unknown_sql_placeholder_fails():
    with pytest.raises(ValueError, match="Unresolved"):
        render_sql("select {{missing}}", {})
