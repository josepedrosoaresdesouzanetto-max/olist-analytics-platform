"""Tiny synthetic contracts; no Kaggle download or secrets needed in CI."""

import csv
import json
import shutil
from pathlib import Path
import pytest
from olist.ingestion import register_source

PROJECT = Path(__file__).resolve().parents[1]


@pytest.fixture
def sample_root(tmp_path):
    for folder in ["config", "sql"]:
        shutil.copytree(PROJECT / folder, tmp_path / folder)
    external = tmp_path / "data/external"
    external.mkdir(parents=True)
    for filename in ["metas_comerciais.xlsx", "ibge_states_response.json"]:
        shutil.copy(PROJECT / "data/external" / filename, external / filename)
    schemas = json.loads((tmp_path / "config/schemas.json").read_text())
    raw = tmp_path / "data/raw"
    raw.mkdir()

    def ident(n):
        return f"{n:032x}"

    rows = {
        "customers": [
            [ident(11), ident(101), "1234", "Sao Paulo", "SP"],
            [ident(12), ident(101), "20000", "Rio", "RJ"],
            [ident(13), ident(103), "1234", "Sao Paulo", "SP"],
        ],
        "geolocation": [["1234", -23.5, -46.6, "Sao Paulo", "SP"], ["1234", -23.5, -46.6, "Sao Paulo", "SP"]],
        "orders": [
            [
                ident(1),
                ident(11),
                "delivered",
                "2017-01-01 10:00:00",
                "2017-01-01 11:00:00",
                "2017-01-02 10:00:00",
                "2017-01-05 23:59:59",
                "2017-01-05 00:00:00",
            ],
            [
                ident(2),
                ident(12),
                "delivered",
                "2017-02-01 10:00:00",
                "2017-02-01 11:00:00",
                "2017-02-02 10:00:00",
                "2017-02-10 10:00:00",
                "2017-02-08 00:00:00",
            ],
            [ident(3), ident(13), "canceled", "2017-03-01 10:00:00", "", "", "", "2017-03-10 00:00:00"],
        ],
        "order_items": [
            [ident(1), 1, ident(21), ident(31), "2017-01-03 10:00:00", "100.00", "10.00"],
            [ident(1), 2, ident(22), ident(32), "2017-01-03 10:00:00", "50.00", "5.00"],
            [ident(2), 1, ident(21), ident(31), "2017-02-03 10:00:00", "200.00", "20.00"],
        ],
        "payments": [
            [ident(1), 1, "credit_card", 2, "100.00"],
            [ident(1), 2, "voucher", 1, "65.00"],
            [ident(2), 1, "boleto", 1, "220.00"],
        ],
        "reviews": [
            [ident(41), ident(1), 4, "", "", "2017-01-06 00:00:00", "2017-01-06 12:00:00"],
            [ident(42), ident(1), 5, "", "", "2017-01-06 00:00:00", "2017-01-07 12:00:00"],
            [ident(41), ident(2), 1, "", "", "2017-02-11 00:00:00", "2017-02-12 12:00:00"],
        ],
        "products": [
            [ident(21), "books", 5, 20, 1, 100, 10, 10, 10],
            [ident(22), "books", 5, 20, 1, 100, 10, 10, 10],
        ],
        "sellers": [[ident(31), "1234", "Sao Paulo", "SP"], [ident(32), "20000", "Rio", "RJ"]],
        "category_translation": [["books", "books"]],
    }
    for table, contract in schemas.items():
        with (raw / contract["file"]).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(contract["columns"])
            writer.writerows(rows[table])
    register_source(tmp_path, "synthetic unit/integration fixture, not Olist observations")
    return tmp_path
