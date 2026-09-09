// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "data_quality_results.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"run_id", type text},
        {"check_name", type text},
        {"table_name", type text},
        {"column_name", type text},
        {"dimension", type text},
        {"severity", type text},
        {"records_checked", Int64.Type},
        {"records_failed", Int64.Type},
        {"failure_rate", type number},
        {"execution_timestamp", type datetimezone},
        {"description", type text},
        {"include_in_score", type logical}
    }, "en-US")
in
    Typed
