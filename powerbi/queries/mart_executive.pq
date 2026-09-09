// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_executive.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"orders", Int64.Type},
        {"delivered_orders", Int64.Type},
        {"approved_orders", Int64.Type},
        {"customers", Int64.Type},
        {"gmv", Currency.Type},
        {"freight", Currency.Type},
        {"items", Int64.Type},
        {"logistics_eligible", Int64.Type},
        {"late_orders", Int64.Type},
        {"average_review", type number},
        {"average_delivery_days", type number},
        {"comparable_month", type logical},
        {"average_order_value", type number},
        {"on_time_rate", type number},
        {"mom_growth", type number},
        {"yoy_growth", type number},
        {"rolling_3m_gmv", type number}
    }, "en-US")
in
    Typed
