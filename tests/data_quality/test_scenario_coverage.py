from pathlib import Path

import duckdb
import pytest

DB = Path(__file__).resolve().parents[2] / "database/analytics.duckdb"
pytestmark = pytest.mark.skipif(not DB.exists(), reason="Real warehouse is generated locally")


def test_partial_baselines_are_retained_but_excluded():
    with duckdb.connect(str(DB), read_only=True) as connection:
        assert connection.execute("SELECT count(*) FROM fact_targets").fetchone()[0] == 60
        assert (
            connection.execute(
                "SELECT count(*) FROM mart_targets WHERE NOT baseline_coverage_sufficient"
            ).fetchone()[0]
            == 5
        )
        assert (
            connection.execute(
                "SELECT count(*) FROM mart_targets WHERE NOT baseline_coverage_sufficient AND attainment_scenario IS NOT NULL"
            ).fetchone()[0]
            == 0
        )
        assert (
            connection.execute(
                "SELECT comparable_month FROM mart_executive WHERE month=DATE '2017-01-01'"
            ).fetchone()[0]
            is False
        )
