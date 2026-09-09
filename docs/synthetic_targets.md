# Synthetic business targets: methodology and coverage

**source_type = SYNTHETIC_BUSINESS_TARGET; real_olist_target = false.**

The workbook is an auxiliary corporate-style Excel input. It does not contain real Olist targets and is never used as evidence for real business performance.

## Baseline and assumption

For each buyer macroregion and each calendar month of 2017, sum item prices of orders whose final observed status is delivered, grouped by purchase month. Join buyer UF to the official IBGE macroregion. Exclude freight from this GMV baseline. The corresponding target month is the same calendar month in 2018.

`target_gmv_brl = ROUND(baseline_gmv_brl × (1 + target_growth_pct), 2)`.

The **10% growth** input is an illustrative, editable scenario assumption chosen to demonstrate planning integration. It is not statistically estimated, not a corporate commitment, not an Olist target, and not a forecast. `scenario_type = BASE_GROWTH_10PCT`. The Excel formula is visible in column F; growth inputs are in column E. Changing growth also requires a consistent scenario label. The model is retrospective because final delivery status was observed after purchases; it must not be represented as an ex ante forecast backtest.

## Eligibility before attainment

Every run recomputes historical coverage from facts in `analysis_month_coverage` and `mart_targets`:

1. Baseline month starts no earlier than the first observed purchase and ends no later than the last observed purchase.
2. At least one purchase is observed on **every calendar day across the dataset**, not necessarily in every region. This conservative rule cannot distinguish missing data from a genuine day without sales; failures mean insufficient evidence of full coverage, not proven source corruption.
3. The region has at least **30 delivered orders** that month. This is a transparent minimum-volume safeguard, consistent with seller comparison policy, not a guarantee of statistical precision.
4. Workbook baseline equals the recomputed regional historical GMV exactly.
5. Target month is within the conservative comparison window (February 2017 through July 2018, restricted to actual target rows in 2018). Months outside are excluded from attainment.

If a condition fails, the original baseline and target remain visible; `attainment_scenario` is NULL and the reason is exposed. January 2017 has purchase observations on **27 of 31 days**, so all five January 2018 regional scenario rows are excluded. Norte additionally has only **17 delivered orders** in its January baseline. The other **55 regional baselines** pass the stated baseline checks; this does not establish complete marketplace coverage. Current-year cutoff excludes August–December 2018 from attainment as well.

The `scenario_metadata` sheet documents methodology, purpose, 10% premise, false real-target flag, volume floor and all 60 baseline coverage rows. The analytical SQL recomputes coverage; the sheet is the reviewed source snapshot. Do not alter source labels to imply affiliation.

## Lineage and refresh

Olist orders + items + customers + IBGE UFs → `scripts/target_baseline.py` → `target_baseline.json` → Excel historical inputs/formulas → `read_targets()` → `ext_targets` → `fact_targets` → coverage-validated `mart_targets` → isolated Power BI portfolio scenario panel.

Recompute historical inputs with `python scripts/target_baseline.py` after download. The checked-in workbook is the versioned business input; the pipeline reads it as supplied, never rewrites it. To change assumptions, edit Excel, recalculate/save, rerun pipeline and verify baseline/formula validation. Do not replace actual observed sales with simulated values. No report recommendation depends on the scenario panel.
