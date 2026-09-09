// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_order_sellers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"seller_id", type text},
        {"item_value", Currency.Type},
        {"freight_value", Currency.Type},
        {"customer_id", type text},
        {"purchase_date", type date},
        {"is_delivered", type logical},
        {"is_late", type logical},
        {"delivery_days", type number},
        {"latest_review_score", Int64.Type},
        {"seller_count", Int64.Type}
    }, "en-US")
in
    Typed
