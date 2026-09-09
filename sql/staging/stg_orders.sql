-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_orders AS
SELECT source_row,
lower(nullif(trim("order_id"), '')) AS "order_id",
lower(nullif(trim("customer_id"), '')) AS "customer_id",
lower(nullif(trim("order_status"), '')) AS "order_status",
CAST(nullif(trim("order_purchase_timestamp"), '') AS TIMESTAMP) AS "order_purchase_timestamp",
CAST(nullif(trim("order_approved_at"), '') AS TIMESTAMP) AS "order_approved_at",
CAST(nullif(trim("order_delivered_carrier_date"), '') AS TIMESTAMP) AS "order_delivered_carrier_date",
CAST(nullif(trim("order_delivered_customer_date"), '') AS TIMESTAMP) AS "order_delivered_customer_date",
CAST(nullif(trim("order_estimated_delivery_date"), '') AS TIMESTAMP) AS "order_estimated_delivery_date"
FROM raw_orders;
