// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_logistics.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"state_code", type text},
        {"region", type text},
        {"delivered_orders", Int64.Type},
        {"eligible_orders", Int64.Type},
        {"late_orders", Int64.Type},
        {"delivery_days_sum", type number},
        {"delivery_days_count", Int64.Type},
        {"average_delivery_days", type number},
        {"average_delay_late_only", type number},
        {"freight", Currency.Type},
        {"gmv", Currency.Type},
        {"average_approval_hours", type number},
        {"average_purchase_to_ship_days", type number},
        {"late_rate", type number}
    }, "en-US")
in
    Typed
