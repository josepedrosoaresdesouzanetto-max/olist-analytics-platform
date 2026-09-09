# Architecture

```mermaid
flowchart TD
  CSV[Olist CSV / Kaggle] --> I[Ingestion + SHA-256]
  API[IBGE REST / 27 UFs] --> CACHE[Validated reference cache]
  XLS[Excel / synthetic historical scenarios] --> XVAL[Schema + formula validation]
  I --> RAW[Immutable RAW]
  RAW --> STG[Typed staging / DuckDB]
  CACHE --> STG
  XVAL --> STG
  STG --> DQ[72 scoped quality checks]
  DQ -->|Critical failure| Q[Evidence quarantine + rollback]
  DQ -->|Pass with documented warnings| INT[Aggregate child tables by order]
  INT --> STAR[Conformed dimensions + facts]
  STAR --> MART[Commercial / CX / Logistics / Sellers / Quality marts]
  STAR --> CHECK[Independent CSV + Decimal reconciliation]
  CHECK --> EXPORT[Versioned CSV + Parquet exports]
  MART --> EXPORT
  EXPORT --> BI[Power BI import / M / DAX / six-page specification]
  MART --> REPORT[SQL analyses + executive report]
  REPORT --> DEC[Business hypotheses and measured follow-up]
```

## Runtime

Python 3.11+ orchestrates immutable source validation, requests-based REST, openpyxl **reading**, and SQL transformations in DuckDB. Monetary values are `DECIMAL(18,2)`. CSV files are scanned by DuckDB, not loaded into pandas for production transformation. Parquet offers typed compressed exchange and quarantine storage without a separate pyarrow dependency. Pandas/matplotlib are development-only exploration/figure tools.

DuckDB is the single analytical engine. PostgreSQL/Docker were optional in the brief and are deliberately omitted: this local portfolio dataset does not need a server. Configuration uses standard-library TOML instead of YAML to avoid adding PyYAML. The repository must remain available when using the editable package; SQL/config live alongside the source.

`database/analytics.duckdb` holds raw snapshots, staging, intermediates, dimensions, facts, marts and run history. Full refresh executes within one transaction. Failure rolls back analytical changes and preserves run logging. Successful exports are versioned by run_id; `data/processed/latest.json` is published after export and commit. Consumers select one complete run directory. Failed runs may leave forensic output folders but cannot replace the latest pointer.

No shared cloud service is deployed. One writer per warehouse; concurrent writes fail through DuckDB locking. Archival/retention of local run folders is manual and never deletes raw data automatically.
