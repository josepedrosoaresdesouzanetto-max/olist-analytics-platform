-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_sellers AS
SELECT source_row,
lower(nullif(trim("seller_id"), '')) AS "seller_id",
lpad(nullif(trim("seller_zip_code_prefix"), ''), 5, '0') AS "seller_zip_code_prefix",
lower(nullif(trim("seller_city"), '')) AS "seller_city",
upper(nullif(trim("seller_state"), '')) AS "seller_state"
FROM raw_sellers;
