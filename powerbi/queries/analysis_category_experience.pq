// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_category_experience.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"category_key", type text},
        {"orders", Int64.Type},
        {"items", Int64.Type},
        {"gmv", Currency.Type},
        {"freight", Currency.Type},
        {"average_delivery_days", type number},
        {"average_review", type number},
        {"reviewed_orders", Int64.Type},
        {"late_rate", type number}
    }, "en-US")
in
    Typed
