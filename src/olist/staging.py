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
                raise ValueError(f"Schema drift in {path.name}: expected {list(contract['columns'])}, got {header}")
        connection.execute(f"CREATE OR REPLACE TABLE raw_{table} AS SELECT row_number() OVER () AS source_row, * FROM read_csv('{sql_path(path)}', header=true, all_varchar=true, sample_size=-1, strict_mode=true, encoding='utf-8')")
        count = connection.execute(f"SELECT count(*) FROM raw_{table}").fetchone()[0]
        if count == 0:
            raise ValueError(f"Empty source: {path.name}")
        nulls = {}
        expressions = []
        for column, dtype in contract["columns"].items():
            value = f"nullif(trim(\"{column}\"), '')"
            nulls[column] = connection.execute(f"SELECT count(*) FILTER (WHERE {value} IS NULL) FROM raw_{table}").fetchone()[0]
            if dtype != "VARCHAR":
                invalid = connection.execute(f"SELECT count(*) FROM raw_{table} WHERE {value} IS NOT NULL AND try_cast({value} AS {dtype}) IS NULL").fetchone()[0]
                if invalid:
                    raise ValueError(f"Type drift {table}.{column}: {invalid} values cannot cast to {dtype}")
                value = f"CAST({value} AS {dtype})"
            elif column.endswith('_state'):
                value = f"upper({value})"
            elif column.endswith('_city') or column.startswith('product_category') or column.endswith('_id') or column in ('order_status', 'payment_type'):
                value = f"lower({value})"
            elif column.endswith('_zip_code_prefix'):
                value = f"lpad({value}, 5, '0')"
            alias = column.replace('_lenght', '_length')
            expressions.append(f'{value} AS "{alias}"')
        connection.execute((root / f"sql/staging/stg_{table}.sql").read_text(encoding="utf-8"))
        cols = ','.join(f'"{c}"' for c in contract['columns'])
        duplicates = count - connection.execute(f"SELECT count(*) FROM (SELECT DISTINCT {cols} FROM raw_{table})").fetchone()[0]
        inferred = connection.execute(f"DESCRIBE SELECT * FROM read_csv('{sql_path(path)}', sample_size=-1)").fetchall()
        profiles.append({"table": table, "file": path.name, "encoding": "utf-8", "rows": count,
                         "column_count": len(header), "size_bytes": path.stat().st_size,
                         "columns": header, "inferred_types": {r[0]:r[1] for r in inferred},
                         "nulls": nulls, "exact_duplicates": duplicates})
        total += count
        logging.info("Staged %s: %s rows", table, count)
    return profiles, total
