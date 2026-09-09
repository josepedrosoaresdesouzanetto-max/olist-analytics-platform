-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_payments AS
SELECT source_row,
lower(nullif(trim("order_id"), '')) AS "order_id",
CAST(nullif(trim("payment_sequential"), '') AS INTEGER) AS "payment_sequential",
lower(nullif(trim("payment_type"), '')) AS "payment_type",
CAST(nullif(trim("payment_installments"), '') AS INTEGER) AS "payment_installments",
CAST(nullif(trim("payment_value"), '') AS DECIMAL(18,2)) AS "payment_value"
FROM raw_payments;
