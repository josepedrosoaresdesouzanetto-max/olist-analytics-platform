# Build the report in Power BI Desktop

The environment had no running or standard-installed Power BI Desktop. A valid native PBIX could not be produced or tested. The repository supplies real output data and all implementation instructions; Power BI syntax is statically reviewed, not claimed executed.

1. Run the pipeline, then open `data/processed/latest.json`. It names exactly one successful run folder. Do not import all historical folders together.
2. Start a blank Power BI report. Choose **Transform data → Manage parameters → New parameter**. Name it `pDataFolder`, type Text, value the absolute run folder on your machine, including final slash/backslash. No project source file contains the user's absolute path.
3. For each required table, **New Source → Blank Query → Advanced Editor**; paste the matching `powerbi/queries/<table>.pq`. Rename query to that table name. The generated M applies exact types and en-US parsing to machine-readable decimals; display formatting can be pt-BR. CSV uses UTF-8 and standard quote handling.
4. Load the six dimensions and base facts, plus the specific marts/analysis/quality tables required by the visual specification. `data_quality_issues` is intentionally Parquet-only and usually too detailed for report import; inspect locally through DuckDB. Keep disabled-load queries only when used as intermediate imports.
5. Disable Auto Date/Time and automatic relationship detection. Create exactly the 15 relationships in `powerbi/relationships.json`, all one-to-many/single. No fact-to-fact or target-to-actual link.
6. Mark `dim_date` as date table using its `date` column. Sort month by month_number; year_month sorts chronologically as YYYY-MM. Hide IDs, technical columns and implicit numeric aggregations from report view.
7. Add measures from `powerbi/dax_measures.md` individually, checking formats: monetary Currency BRL 2 decimals, percentages 1–2 decimals, days 1 decimal, counts whole numbers. Do not paste an entire multi-measure code block into a single measure.
8. Import the JSON theme and build the six pages from `dashboard_specification.md`. Set slicer interactions explicitly, especially disconnected scenario and snapshot panels. Scenario panel title: **Cenário de portfólio — não são metas reais da Olist**.
9. Reconcile no-filter cards to the generated metrics JSON; exercise state/date/category/seller filters and the listed boundary cases. Save PBIX only after these checks. Optional Power BI Service publication requires the user's own account/license and is outside this local build.
10. Refresh: rerun pipeline, update pDataFolder to the new successful snapshot and refresh all tables together. Local CSV refresh in the Service requires configured gateway/storage; do not pretend the local folder is cloud-accessible.

Source references: [Microsoft file data sources](https://learn.microsoft.com/en-us/power-bi/connect-data/desktop-data-sources), [relationships](https://learn.microsoft.com/en-us/power-bi/transform-model/desktop-relationships-understand), [TREATAS](https://learn.microsoft.com/en-us/dax/treatas-function-dax).
