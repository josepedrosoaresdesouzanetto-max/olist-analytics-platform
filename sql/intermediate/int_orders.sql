-- Grain: one order. Each child source is aggregated BEFORE joining.
CREATE OR REPLACE TABLE int_item_totals AS
SELECT order_id, count(*) AS item_count, sum(price) AS item_value,
       sum(freight_value) AS freight_value, count(DISTINCT seller_id) AS seller_count
FROM stg_order_items GROUP BY order_id;
CREATE OR REPLACE TABLE int_payment_totals AS
SELECT order_id, sum(payment_value) AS payment_value, count(*) AS payment_count
FROM stg_payments GROUP BY order_id;
-- A review ID alone is not unique. Keep all observations; select one for order-level CX.
CREATE OR REPLACE TABLE int_review_latest AS
SELECT * EXCLUDE(rn) FROM (
 SELECT *, row_number() OVER (
   PARTITION BY order_id ORDER BY review_answer_timestamp DESC,
   review_creation_date DESC, review_id DESC, source_row DESC
 ) AS rn FROM stg_reviews
) WHERE rn = 1;
CREATE OR REPLACE TABLE int_orders AS
SELECT o.*, c.customer_unique_id, c.customer_state AS state_code,
       coalesce(i.item_count,0) AS item_count, coalesce(i.item_value,0)::DECIMAL(18,2) AS item_value,
       coalesce(i.freight_value,0)::DECIMAL(18,2) AS freight_value,
       coalesce(i.seller_count,0) AS seller_count, p.payment_value,
       coalesce(p.payment_count,0) AS payment_count,
       r.review_score AS latest_review_score,
       r.review_id AS latest_review_id,
       p.payment_value - (i.item_value + i.freight_value) AS payment_delta
FROM stg_orders o
LEFT JOIN stg_customers c USING(customer_id)
LEFT JOIN int_item_totals i USING(order_id)
LEFT JOIN int_payment_totals p USING(order_id)
LEFT JOIN int_review_latest r USING(order_id);
