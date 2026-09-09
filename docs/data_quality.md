# Data quality operating contract

The executable rule catalog is [quality_checks.json](../config/quality_checks.json). Each rule names table, columns, dimension, severity, eligible population, failure predicate, interpretation and score inclusion. [Latest report](../reports/data_quality/quality_report.md) contains actual counts and rates; row-level evidence is generated in data/quarantine.

## Required distinctions

- Source file exact duplicates differ from duplicate business keys. Reused review_id across orders is valid at the observed composite grain. Geolocation has no declared unique key and repeated rows do not break the fact model.
- Optional review comments are profiled as missing, not classified as failures of mandatory completeness.
- Temporal ordering is checked only when both events exist. Carrier-before-approval is a diagnostic inconsistency requiring source semantics, not automatic evidence of an impossible shipment.
- Financial reconciliation compares aggregated payments with item prices plus freight using exact decimals and R$ 0.01 tolerance. It does not compare payment with price alone and never multiplies by installments.
- Category coverage retains an explicit unknown member and translation fallbacks. No dropped product or order.
- Quarantine contains a copy of flagged staging records with source_row and JSON; it does not silently delete records from facts. The same row can have multiple issues.

## Score and severity

Completeness, validity, uniqueness, integrity and consistency each receive one equal weight. For a dimension, compute the mean of `1 - records_failed / records_checked` over eligible included rules; multiply by 100. Overall score is mean of the dimension scores. Rules with zero eligible rows and diagnostic rules are excluded. Equal weighting is a declared monitoring convention, not statistically inferred quality or a probability; show failures and severity next to the score. Version the catalog with Git before comparing runs under changed rules.

CRITICAL: invalid core key, duplicate grain, orphan relationship or essential invalid monetary/domain value; blocks output transaction. HIGH: localized missing data that materially affects metrics. MEDIUM: anomalies to investigate with bounded analytical exclusions. LOW: auxiliary coverage or benign-grain diagnostics. No severity-dependent score weighting hides these distinctions.

`raw_null_rate` is missing cells / all raw cells including optional text. `raw_duplicate_rate` is excess fully duplicated rows / all raw rows; geolocation dominates this diagnostic. `duplicate_key_rate` counts rows affected by broken primary keys, not repeated nonkeys. `completeness_failure_rate` covers rule-observations and must not be relabeled raw null rate. Integrity score includes translation coverage as well as core parent checks; critical FK failures are displayed separately.

History records actual pipeline runs, often on unchanged source data; it does not imply historical improvement in Olist operations. Real-data tests are local; CI uses synthetic adversarial data to exercise gates without distributing the dataset.
