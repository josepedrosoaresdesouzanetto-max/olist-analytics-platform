# ETL / ELT documentation

| Stage | Implementation | Contract / failure behavior |
|---|---|---|
| Source | Official Kaggle ZIP, IBGE states API, versioned Excel | Source manifest, original license, synthetic labels |
| Extraction | `ingestion.download`, `api.get_states`, `excel.read_targets` | HTTP status, timeouts, bounded retries for IBGE, cache validation, Excel types/formulas |
| Raw | Nine CSVs in data/raw | Never overwrite; verify all SHA-256 hashes before staging |
| Staging | Python schema guards + sql/staging | Exact ordered headers, UTF-8 with optional BOM, strict CSV parser, nonempty files, explicit casts |
| Validation | config/quality_checks.json | 72 rules; critical key/domain/referential errors block transaction |
| Intermediate | int_item_totals, int_payment_totals, int_review_latest, int_orders | Preaggregate children to order before joins |
| Modeling | sql/dimensions + sql/facts | Six conformed dimensions, six facts including associative seller fact and synthetic target fact |
| Marts | sql/marts | Purpose-specific grains, explicit denominators, independent scenario coverage |
| Consumption | Versioned CSV/Parquet, Power Query, DAX | Single successful run per import; no native PBIX claimed |

## Rules and type handling

Identifiers remain text, preserving ZIP leading zeros. Text keys/categories are trimmed and lowercased, UF uppercased. Empty strings become NULL. Original `product_name_lenght` and `product_description_lenght` typos become `_length` in staging. Translation CSV has a UTF-8 BOM; it is decoded as an encoding marker and not treated as part of the column name. Raw bytes remain unchanged.

Timestamp values have no timezone metadata. Retain local naive clock values as supplied; no unjustified UTC conversion. Audit timestamps use UTC with timezone. Monetary Decimal casts prevent binary-float reconciliation noise. Invalid casts fail before modeling; integer/domain ranges are validated separately.

Latest review rule: per order, order by answer timestamp descending, creation descending, review_id descending, then source_row. Preserve all review rows and flags. Delivered on promised date is on time even at 23:59:59. Missing/negative delivery interval is NULL, excluded from SLA denominator; late delay average includes late eligible deliveries only. Price and freight are not allocated to payment methods or repeated across payments.

## Reproducibility and failures

Run `python -m olist.cli download` then `python -m olist.cli pipeline`. `--offline` uses validated IBGE cache. Initial build needs nine sources plus the included reference/Excel files. `--root` supports a project path independent of the working directory. `.env` is a template only; it is not automatically loaded.

Successful runs replace analytical tables instead of appending. Audit tables accumulate real runs. Raw hash conflicts, changed headers, cast errors, critical DQ, failed independent reconciliation and mart GMV inconsistencies return nonzero exit. Quality evidence is exported before the critical gate so failures remain inspectable even if warehouse changes roll back. Run logs never contain authentication material.

## API contract

Endpoint: https://servicodados.ibge.gov.br/api/v1/localidades/estados . One reference request obtains 27 UFs, IDs, names and macroregions, enabling region segmentation and official UF validation. No municipality matching by unstandardized city strings is attempted. Cache TTL 30 days; monthly refresh is sufficient for this stable reference. Timeouts: 10 s connect / 30 s read. Two retries with backoff for network errors and selected 429/5xx. No retry for ordinary 4xx. Malformed payload is rejected. Validated stale cache is allowed after a refresh failure and logged; absent usable cache fails ingestion. Response timestamp and endpoint are persisted. Regional reference reflects retrieval time, not a historical SCD snapshot.

## Benchmark

`reports/benchmark.csv` records run_id, step, rows and seconds from perf_counter. `rows` means source rows processed so far (staging records all raw input); it is not throughput of each output table. `pipeline_runs.duration_seconds` is warehouse-build duration before export, while `reports/last_run.json` includes export/report time. This distinction prevents misleading comparisons. Tests benchmark only correctness and do not assert machine-specific timing.
