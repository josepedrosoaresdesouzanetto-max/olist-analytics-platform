"""Strict schema/type contracts, all raw fields preserved, row-level lineage."""

import csv
import json
import logging
from pathlib import Path
from .config import sql_path


def stage(connection, root: Path) -> tuple[list[dict], int]:
    schemas = json.loads((root / "config/schemas.json").read_text(encoding="utf-8"))
    profiles = []
    total = 0
    for table, contract in schemas.items():
        path = root / "data/raw" / contract["file"]
        with path.open(encoding="utf-8-sig", errors="strict", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader, None)
            if header != list(contract["columns"]):
                raise ValueError(
                    f"Schema drift in {path.name}: expected {list(contract['columns'])}, got {header}"
                )
        connection.execute(
            f"CREATE OR REPLACE TABLE raw_{table} AS SELECT row_number() OVER () AS source_row, * FROM read_csv('{sql_path(path)}', header=true, all_varchar=true, sample_size=-1, strict_mode=true, encoding='utf-8')"
        )
        count = connection.execute(f"SELECT count(*) FROM raw_{table}").fetchone()[0]
        if count == 0:
            raise ValueError(f"Empty source: {path.name}")
        nulls = {}
        for column, dtype in contract["columns"].items():
            value = f"nullif(trim(\"{column}\"), '')"
            nulls[column] = connection.execute(
                f"SELECT count(*) FILTER (WHERE {value} IS NULL) FROM raw_{table}"
            ).fetchone()[0]
            if dtype != "VARCHAR":
                invalid = connection.execute(
                    f"SELECT count(*) FROM raw_{table} WHERE {value} IS NOT NULL AND try_cast({value} AS {dtype}) IS NULL"
                ).fetchone()[0]
                if invalid:
                    raise ValueError(f"Type drift {table}.{column}: {invalid} values cannot cast to {dtype}")
                # A successful cast can still round silently; reject lossy numeric inputs.
                if dtype == "INTEGER" or dtype.startswith("DECIMAL"):
                    scale = 0 if dtype == "INTEGER" else 2
                    precise = f"try_cast({value} AS DECIMAL(38,10))"
                    lossy = connection.execute(
                        f"SELECT count(*) FROM raw_{table} WHERE {precise} <> round({precise},{scale})"
                    ).fetchone()[0]
                    if lossy:
                        raise ValueError(f"Type precision drift {table}.{column}: {lossy} values would round")
        connection.execute((root / f"sql/staging/stg_{table}.sql").read_text(encoding="utf-8"))
        cols = ",".join(f'"{c}"' for c in contract["columns"])
        duplicates = (
            count
            - connection.execute(
                f"SELECT count(*) FROM (SELECT DISTINCT {cols} FROM raw_{table})"
            ).fetchone()[0]
        )
        inferred = connection.execute(
            f"DESCRIBE SELECT * FROM read_csv('{sql_path(path)}', sample_size=-1)"
        ).fetchall()
        profiles.append(
            {
                "table": table,
                "file": path.name,
                "encoding": "utf-8-sig" if path.read_bytes()[:3] == b'\xef\xbb\xbf' else "utf-8",
                "rows": count,
                "column_count": len(header),
                "size_bytes": path.stat().st_size,
                "columns": header,
                "inferred_types": {r[0]: r[1] for r in inferred},
                "nulls": nulls,
                "exact_duplicates": duplicates,
            }
        )
        total += count
        logging.info("Staged %s: %s rows", table, count)
    return profiles, total
