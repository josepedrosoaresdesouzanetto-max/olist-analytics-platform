# Architecture Decision Records

## ADR-001: DuckDB

**Status:** accepted.

Analytical SQL directly on local files, ACID transactions, exact decimals and Parquet export without server administration. Optional Postgres omitted.

## ADR-002: Fact constellation

**Status:** accepted.

Separate order/item/payment/review grains. Natural anonymized keys remain stable across reruns; no unnecessary surrogate sequence. Shared conformed dimensions with one-way filters.

## ADR-003: Customer identity

**Status:** accepted.

customer_id belongs to one order/customer record; customer_unique_id is the observed repeat-customer identity. Neither is a civil identity; sample history cannot prove full retention.

## ADR-004: Quality strategy

**Status:** accepted.

Critical gates fail transactions. Diagnostic anomalies preserve rows and carry eligibility flags. Score formula is explicit; rows/checks/severity accompany the score.

## ADR-005: Power BI delivery

**Status:** accepted.

Version import contracts, typed M queries, DAX, relationships and the visual specification alongside SQL. Verify exported headers and column references automatically. Rendering and native formula execution still require Desktop validation.

## ADR-006: Financial basis

**Status:** accepted.

Delivered item GMV excludes freight. Paid amounts remain separate. Reconciliation uses price plus freight per order, decimals and 0.01 tolerance.

## ADR-007: Latest review

**Status:** accepted.

Observed composite key is order_id/review_id. Preserve all observations; use latest answered review per order for CX to avoid response/item weighting.

## ADR-008: Geography

**Status:** accepted.

Use buyer UF joined to IBGE macroregion. Avoid arbitrary ZIP/city deduplication and do not reverse-geocode or reidentify people.

## ADR-009: Periods and censoring

**Status:** accepted.

Observed border months and August 2018 onward are excluded from growth comparisons. January 2017 only has 27 observed days; comparisons start February 2017. Even the conservative window is not proof of full coverage.

## ADR-010: Synthetic targets

**Status:** accepted.

Replace initial constant demonstration values with same-month prior-year regional baselines and explicit 10% scenario assumption. Preserve source_type and real_olist_target=false; no actual-business conclusions use attainment.

## ADR-011: Scenario baseline guard

**Status:** accepted.

Require calendar-day coverage, in-range month, at least 30 regional deliveries and exact baseline reconciliation. Retain ineligible rows with NULL attainment and documented reason.

## ADR-012: Immutable and idempotent execution

**Status:** accepted.

SHA-256 manifests reject changed raw. Full-refresh transaction rebuilds outputs; run audit appends. Versioned exports avoid mixing data from different runs.

## ADR-013: Dependencies

**Status:** accepted.

Python standard TOML, csv, decimal and logging reduce dependencies. Requests handles REST, openpyxl reads Excel, DuckDB processes SQL; pandas/matplotlib reserved for development exploration.
