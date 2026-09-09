// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_customer_experience.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"customer_id", type text},
        {"purchase_date", type date},
        {"state_code", type text},
        {"review_score", Int64.Type},
        {"is_late", type logical},
        {"delivery_days", type number},
        {"delay_days", Int64.Type},
        {"freight_value", Currency.Type},
        {"item_value", Currency.Type},
        {"delivery_group", type text},
        {"freight_band", type text}
    }, "en-US")
in
    Typed
