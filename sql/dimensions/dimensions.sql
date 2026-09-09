-- State grain intentionally avoids ambiguous ZIP-to-city matching.
CREATE OR REPLACE TABLE dim_geography AS SELECT * FROM ext_states;
CREATE OR REPLACE TABLE dim_customer AS
SELECT customer_id,customer_unique_id,customer_zip_code_prefix AS zip_prefix,
       customer_city AS city,customer_state AS state_code FROM stg_customers;
CREATE OR REPLACE TABLE dim_seller AS
SELECT seller_id,seller_zip_code_prefix AS zip_prefix,seller_city AS city,
       seller_state AS state_code FROM stg_sellers;
CREATE OR REPLACE TABLE dim_category AS
SELECT DISTINCT coalesce(p.product_category_name,'unknown') AS category_key,
       coalesce(p.product_category_name,'unknown') AS category_pt,
       coalesce(t.product_category_name_english,p.product_category_name,'unknown') AS category_en,
       t.product_category_name IS NOT NULL AS has_translation
FROM stg_products p LEFT JOIN stg_category_translation t USING(product_category_name);
CREATE OR REPLACE TABLE dim_product AS
SELECT product_id,coalesce(product_category_name,'unknown') AS category_key,
       product_name_length,product_description_length,product_photos_qty,
       product_weight_g,product_length_cm,product_height_cm,product_width_cm
FROM stg_products;
-- Full years covering all observed event timestamps (no invented holiday calendar).
CREATE OR REPLACE TABLE dim_date AS
WITH events AS (
 SELECT order_purchase_timestamp AS ts FROM stg_orders
 UNION ALL SELECT order_estimated_delivery_date FROM stg_orders
 UNION ALL SELECT order_delivered_customer_date FROM stg_orders
 UNION ALL SELECT order_approved_at FROM stg_orders
 UNION ALL SELECT order_delivered_carrier_date FROM stg_orders
 UNION ALL SELECT shipping_limit_date FROM stg_order_items
 UNION ALL SELECT review_creation_date FROM stg_reviews
 UNION ALL SELECT review_answer_timestamp FROM stg_reviews
), bounds AS (
 SELECT date_trunc('year',min(ts)) AS lo,
 date_trunc('year',max(ts)) + INTERVAL '1 year' - INTERVAL '1 day' AS hi FROM events
)
SELECT d::DATE AS date,year(d)::INTEGER AS year,quarter(d)::INTEGER AS quarter,
 month(d)::INTEGER AS month_number,strftime(d,'%B') AS month,
 strftime(d,'%Y-%m') AS year_month,week(d)::INTEGER AS week,
 isoyear(d)::INTEGER AS iso_year,day(d)::INTEGER AS day,
 isodow(d)::INTEGER AS day_of_week,strftime(d,'%A') AS day_name,
 isodow(d) IN (6,7) AS is_weekend
FROM bounds,generate_series(lo,hi,INTERVAL '1 day') dates(d);
