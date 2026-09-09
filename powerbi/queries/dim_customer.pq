// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_customer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"customer_id", type text},
        {"customer_unique_id", type text},
        {"zip_prefix", type text},
        {"city", type text},
        {"state_code", type text}
    }, "en-US")
in
    Typed
