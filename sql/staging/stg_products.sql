-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_products AS
SELECT source_row,
lower(nullif(trim("product_id"), '')) AS "product_id",
lower(nullif(trim("product_category_name"), '')) AS "product_category_name",
CAST(nullif(trim("product_name_lenght"), '') AS INTEGER) AS "product_name_length",
CAST(nullif(trim("product_description_lenght"), '') AS INTEGER) AS "product_description_length",
CAST(nullif(trim("product_photos_qty"), '') AS INTEGER) AS "product_photos_qty",
CAST(nullif(trim("product_weight_g"), '') AS INTEGER) AS "product_weight_g",
CAST(nullif(trim("product_length_cm"), '') AS INTEGER) AS "product_length_cm",
CAST(nullif(trim("product_height_cm"), '') AS INTEGER) AS "product_height_cm",
CAST(nullif(trim("product_width_cm"), '') AS INTEGER) AS "product_width_cm"
FROM raw_products;
