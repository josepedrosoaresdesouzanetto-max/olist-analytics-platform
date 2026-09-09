// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_payment_methods.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"payment_type", type text},
        {"payment_records", Int64.Type},
        {"orders", Int64.Type},
        {"paid_value", Currency.Type},
        {"average_payment", type number},
        {"average_installments_known", type number}
    }, "en-US")
in
    Typed
