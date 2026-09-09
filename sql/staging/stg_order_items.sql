-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_order_items AS
SELECT source_row,
lower(nullif(trim("order_id"), '')) AS "order_id",
CAST(nullif(trim("order_item_id"), '') AS INTEGER) AS "order_item_id",
lower(nullif(trim("product_id"), '')) AS "product_id",
lower(nullif(trim("seller_id"), '')) AS "seller_id",
CAST(nullif(trim("shipping_limit_date"), '') AS TIMESTAMP) AS "shipping_limit_date",
CAST(nullif(trim("price"), '') AS DECIMAL(18,2)) AS "price",
CAST(nullif(trim("freight_value"), '') AS DECIMAL(18,2)) AS "freight_value"
FROM raw_order_items;
