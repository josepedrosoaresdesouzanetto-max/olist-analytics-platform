"""Validate synthetic scenario inputs and Excel formula caches before ingestion."""

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from openpyxl import load_workbook

HEADERS = (
    "month",
    "region",
    "baseline_month",
    "baseline_gmv_brl",
    "target_growth_pct",
    "target_gmv_brl",
    "scenario_type",
    "source_type",
)


def read_targets(path: Path) -> list[tuple]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        if "scenario_metadata" not in workbook.sheetnames:
            raise ValueError("Missing scenario_metadata worksheet")
        metadata = dict(
            workbook["scenario_metadata"].iter_rows(min_row=2, max_row=9, max_col=2, values_only=True)
        )
        if (
            metadata.get("real_olist_target") is not False
            or metadata.get("source_type") != "SYNTHETIC_BUSINESS_TARGET"
        ):
            raise ValueError("Scenario must explicitly declare real_olist_target=false")
        values = list(workbook["Metas"].iter_rows(min_col=1, max_col=8, values_only=True))
        if values[0] != HEADERS:
            raise ValueError("Excel target schema changed")
        records, keys = [], set()
        for row in values[1:]:
            if all(v is None for v in row):
                continue
            month, region, baseline_month, base, growth, target, scenario, source = row
            if not isinstance(month, datetime) or not isinstance(baseline_month, datetime):
                raise ValueError("Scenario dates must be Excel dates")
            if (
                month.day != 1
                or baseline_month.day != 1
                or month.year != baseline_month.year + 1
                or month.month != baseline_month.month
            ):
                raise ValueError("Baseline must be the same calendar month in the prior year")
            if (
                region not in {"Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"}
                or source != "SYNTHETIC_BUSINESS_TARGET"
                or not scenario
            ):
                raise ValueError("Invalid synthetic scenario metadata")
            if (
                not all(isinstance(v, (int, float)) for v in (base, growth, target))
                or base <= 0
                or growth <= -1
                or target <= 0
            ):
                raise ValueError(
                    "Invalid baseline, growth, or missing formula cache; recalculate workbook in Excel"
                )
            expected = (Decimal(str(base)) * (1 + Decimal(str(growth)))).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )
            if abs(Decimal(str(target)) - expected) > Decimal("0.001"):
                raise ValueError("Scenario target does not reconcile to baseline x (1+growth)")
            key = (month.date(), region, scenario)
            if key in keys:
                raise ValueError("Duplicate month/region/scenario target")
            keys.add(key)
            records.append(
                (month.date(), region, baseline_month.date(), base, growth, target, scenario, source)
            )
        if not records:
            raise ValueError("Empty scenario source")
        return records
    finally:
        workbook.close()
