// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_cx_groups.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"delivery_group", type text},
        {"orders", Int64.Type},
        {"reviewed_orders", Int64.Type},
        {"average_review", type number},
        {"negative_review_rate", type number},
        {"review_standard_error", type number}
    }, "en-US")
in
    Typed
