// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_order_items.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"order_item_id", Int64.Type},
        {"product_id", type text},
        {"seller_id", type text},
        {"customer_id", type text},
        {"purchase_date", type date},
        {"order_status", type text},
        {"is_delivered", type logical},
        {"shipping_limit_date", type datetime},
        {"item_value", Currency.Type},
        {"freight_value", Currency.Type}
    }, "en-US")
in
    Typed
