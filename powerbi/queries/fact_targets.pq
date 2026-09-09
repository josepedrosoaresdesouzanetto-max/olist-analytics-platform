// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_targets.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"region", type text},
        {"baseline_month", type date},
        {"baseline_gmv_brl", Currency.Type},
        {"target_growth_pct", type number},
        {"target_gmv_brl", Currency.Type},
        {"scenario_type", type text},
        {"source_type", type text}
    }, "en-US")
in
    Typed
