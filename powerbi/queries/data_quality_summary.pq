// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "data_quality_summary.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"run_id", type text},
        {"dimension", type text},
        {"checks_executed", Int64.Type},
        {"records_checked", Int64.Type},
        {"records_failed", Int64.Type},
        {"dimension_score", type number}
    }, "en-US")
in
    Typed
