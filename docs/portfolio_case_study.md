# Olist Analytics Platform — independent portfolio case

## Problem
Operational e-commerce files have different grains, optional events and inconsistent financial/quality signals. Naive joins inflate commercial metrics and undermine decisions.

## My Role
Independent portfolio implementation spanning Analytics Engineering, Data Analysis, Data Quality and BI preparation. This does not represent employment or a client engagement with Olist.

## Solution and Architecture
Python ingestion and strict schema validation → immutable raw → typed DuckDB staging → 72 quality checks → dimensional facts → marts → reconciled metrics and Power BI import package. IBGE adds macroregions; Excel contributes a documented synthetic planning scenario based on historical data.

## Key Challenges
Avoid item/payment/review fan-out, distinguish customer identities, select one review per order, handle valid source sparsity and exclude partial historical baselines from scenario attainment without losing source records.

## What I Built
Reusable scripts, SQL layers, independent Decimal reconciliation, quarantine, transaction rollback, idempotent refresh, run observability, CI tests, a dictionary and decision log, six-page BI specification, DAX, theme and typed import queries.

## Technologies
Python, SQL, DuckDB, REST API, Excel, CSV, Parquet, pytest, GitHub Actions, dimensional modeling, Power Query and DAX. Power BI Desktop visualization is specified for local construction; a native PBIX is not claimed.

## Results and Business Insights
Executed data contains 99,441 orders and R$ 13,221,498.11 delivered item GMV. 93.23% of eligible delivered orders arrived on time under the calendar-date rule. Late deliveries have lower observed reviews; this is association, not causal evidence. Detailed executed figures and recommendations: [executive report](../reports/business/executive_summary.md).

## What I Learned
Grain and denominator design matter more than chart volume. Source anomalies need documented interpretation, exact decimal arithmetic changes reconciliation counts, and a high average DQ score never replaces critical exceptions. Planning scenarios need explicit coverage checks and must remain distinct from facts about historical business performance.
