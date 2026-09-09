// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "pipeline_runs.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"run_id", type text},
        {"started_at", type datetimezone},
        {"finished_at", type datetimezone},
        {"status", type text},
        {"rows_processed", Int64.Type},
        {"quality_checks", Int64.Type},
        {"quality_failures", Int64.Type},
        {"duration_seconds", type number},
        {"error_message", type text}
    }, "en-US")
in
    Typed
