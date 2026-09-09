// Import one successful snapshot. pDataFolder is the run directory, with a trailing / or backslash.
let
    Source = Csv.Document(File.Contents(pDataFolder & "dim_product.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"product_id", type text},
        {"category_key", type text},
        {"product_name_length", Int64.Type},
        {"product_description_length", Int64.Type},
        {"product_photos_qty", Int64.Type},
        {"product_weight_g", Int64.Type},
        {"product_length_cm", Int64.Type},
        {"product_height_cm", Int64.Type},
        {"product_width_cm", Int64.Type}
    }, "en-US")
in
    Typed
