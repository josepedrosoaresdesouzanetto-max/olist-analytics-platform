// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_month_coverage.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"observed_orders", Int64.Type},
        {"global_observed_days", Int64.Type},
        {"calendar_days", Int64.Type},
        {"calendar_coverage_sufficient", type logical}
    }, "en-US")
in
    Typed
