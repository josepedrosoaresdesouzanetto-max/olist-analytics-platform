-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_customers AS
SELECT source_row,
lower(nullif(trim("customer_id"), '')) AS "customer_id",
lower(nullif(trim("customer_unique_id"), '')) AS "customer_unique_id",
lpad(nullif(trim("customer_zip_code_prefix"), ''), 5, '0') AS "customer_zip_code_prefix",
lower(nullif(trim("customer_city"), '')) AS "customer_city",
upper(nullif(trim("customer_state"), '')) AS "customer_state"
FROM raw_customers;
