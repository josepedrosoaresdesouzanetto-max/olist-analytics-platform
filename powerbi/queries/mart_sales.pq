// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "mart_sales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"month", type date},
        {"category_key", type text},
        {"state_code", type text},
        {"orders", Int64.Type},
        {"items", Int64.Type},
        {"gmv", Currency.Type},
        {"freight", Currency.Type}
    }, "en-US")
in
    Typed
