// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "analysis_outliers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text},
        {"item_value", Currency.Type},
        {"freight_value", Currency.Type},
        {"delivery_days", type number},
        {"value_fence", Currency.Type},
        {"freight_fence", Currency.Type},
        {"delivery_fence", type number},
        {"value_outlier", type logical},
        {"freight_outlier", type logical},
        {"delivery_outlier", type logical}
    }, "en-US")
in
    Typed
