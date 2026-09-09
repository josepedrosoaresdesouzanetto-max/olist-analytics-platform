// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_sellers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"seller_id", type text},
        {"delivered_orders", Int64.Type},
        {"gmv", Currency.Type},
        {"freight", Currency.Type},
        {"logistics_eligible", Int64.Type},
        {"late_orders", Int64.Type},
        {"average_delivery_days", type number},
        {"reviewed_orders", Int64.Type},
        {"average_review", type number},
        {"multi_seller_orders", Int64.Type},
        {"late_rate", type number},
        {"volume_eligible", type logical},
        {"operational_flag", type text},
        {"gmv_rank", Int64.Type}
    }, "en-US")
in
    Typed
