// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_targets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"region", type text},
        {"baseline_month", type date},
        {"baseline_gmv_brl", Currency.Type},
        {"target_growth_pct", type number},
        {"target_gmv_brl", Currency.Type},
        {"scenario_type", type text},
        {"source_type", type text},
        {"actual_gmv", Currency.Type},
        {"recomputed_baseline_gmv", Currency.Type},
        {"baseline_orders", Int64.Type},
        {"global_observed_days", Int64.Type},
        {"calendar_days", Int64.Type},
        {"baseline_coverage_sufficient", type logical},
        {"baseline_coverage_reason", type text},
        {"comparable_month", type logical},
        {"attainment_scenario", type number}
    }, "en-US")
in
    Typed
