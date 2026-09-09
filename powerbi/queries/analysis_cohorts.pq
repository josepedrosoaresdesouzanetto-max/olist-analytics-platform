// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_cohorts.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"cohort", type date},
        {"cohort_size", Int64.Type},
        {"age", Int64.Type},
        {"observed_month", type date},
        {"active_customers", Int64.Type},
        {"observed_repeat_rate", type number}
    }, "en-US")
in
    Typed
