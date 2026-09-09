"""Read the explicitly simulated business Excel source; validate its grain."""
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

def read_targets(path: Path) -> list[tuple]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook["Metas"]
        values = list(sheet.iter_rows(min_col=1, max_col=4, values_only=True))
        if values[0] != ("month", "region", "target_gmv_brl", "source_type"):
            raise ValueError("Excel target schema changed")
        records = []
        keys = set()
        for month, region, value, source in values[1:]:
            if all(x is None for x in (month, region, value, source)):
                continue
            if not isinstance(month, datetime) or month.day != 1 or not isinstance(value, (int, float)) or value <= 0 or region not in {"Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"} or source != "SIMULATED_PORTFOLIO":
                raise ValueError("Invalid simulated target record")
            key = (month.date(), region)
            if key in keys:
                raise ValueError("Duplicate month/region target")
            keys.add(key)
            records.append((*key, value, source))
        if not records:
            raise ValueError("Empty target workbook")
        return records
    finally:
        workbook.close()
