import json

import duckdb
import pytest
import requests

from olist.api import get_states
from olist.staging import stage


@pytest.mark.parametrize("old,new", [("100.00", "100.001"), (",1,", ",1.5,")])
def test_numeric_precision_cannot_round_silently(sample_root, old, new):
    path = sample_root / "data/raw/olist_order_items_dataset.csv"
    path.write_text(path.read_text().replace(old, new, 1))
    with duckdb.connect() as connection, pytest.raises(ValueError, match="precision"):
        stage(connection, sample_root)


def test_api_network_failure_uses_validated_stale_cache(sample_root, monkeypatch):
    cache = sample_root / "data/external/ibge_states_response.json"
    payload = json.loads(cache.read_text(encoding="utf-8"))
    payload["retrieved_at"] = "2000-01-01T00:00:00+00:00"
    cache.write_text(json.dumps(payload), encoding="utf-8")

    class FailingSession:
        def mount(self, prefix, adapter):
            assert adapter.max_retries.total == 2

        def get(self, url, timeout):
            assert timeout == (10, 30)
            raise requests.Timeout("simulated timeout")

        def close(self):
            pass

    monkeypatch.setattr(requests, "Session", FailingSession)
    assert len(get_states(sample_root)) == 27
