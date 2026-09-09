// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_data_quality.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"run_id", type text},
        {"data_quality_score", type number},
        {"checks_executed", Int64.Type},
        {"checks_failed", Int64.Type},
        {"critical_checks_failed", Int64.Type},
        {"completeness_failure_rate", type number},
        {"raw_null_rate", type number},
        {"raw_duplicate_rate", type number},
        {"duplicate_key_rate", type number},
        {"referential_integrity_score", type number}
    }, "en-US")
in
    Typed
