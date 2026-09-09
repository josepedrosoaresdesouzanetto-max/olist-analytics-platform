// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "fact_orders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"customer_id", type text},
        {"customer_unique_id", type text},
        {"state_code", type text},
        {"order_status", type text},
        {"purchase_date", type date},
        {"approved_date", type date},
        {"delivered_date", type date},
        {"estimated_date", type date},
        {"order_purchase_timestamp", type datetime},
        {"order_approved_at", type datetime},
        {"order_delivered_carrier_date", type datetime},
        {"order_delivered_customer_date", type datetime},
        {"order_estimated_delivery_date", type datetime},
        {"item_count", Int64.Type},
        {"item_value", Currency.Type},
        {"freight_value", Currency.Type},
        {"payment_count", Int64.Type},
        {"payment_value", Currency.Type},
        {"seller_count", Int64.Type},
        {"latest_review_score", Int64.Type},
        {"latest_review_id", type text},
        {"payment_delta", Currency.Type},
        {"is_delivered", type logical},
        {"is_approved", type logical},
        {"delivery_days", type number},
        {"approval_hours", type number},
        {"purchase_to_ship_days", type number},
        {"is_late", type logical},
        {"delay_days", Int64.Type},
        {"has_event_sequence_issue", type logical}
    }, "en-US")
in
    Typed
