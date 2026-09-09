// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_pareto.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"seller_id", type text},
        {"gmv", Currency.Type},
        {"seller_position", Int64.Type},
        {"total_sellers", Int64.Type},
        {"cumulative_gmv_share", type number}
    }, "en-US")
in
    Typed
