// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_customer_segments.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"customer_unique_id", type text},
        {"orders", Int64.Type},
        {"gmv", Currency.Type},
        {"first_purchase", type date},
        {"last_purchase", type date},
        {"segment", type text}
    }, "en-US")
in
    Typed
