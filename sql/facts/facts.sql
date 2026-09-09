-- Grain: one order, including orders without item or payment records.
CREATE OR REPLACE TABLE fact_orders AS
SELECT order_id,customer_id,customer_unique_id,state_code,order_status,
 order_purchase_timestamp::DATE AS purchase_date,
 order_approved_at::DATE AS approved_date,
 order_delivered_customer_date::DATE AS delivered_date,
 order_estimated_delivery_date::DATE AS estimated_date,
 order_purchase_timestamp,order_approved_at,order_delivered_carrier_date,
 order_delivered_customer_date,order_estimated_delivery_date,
 item_count,item_value,freight_value,payment_count,payment_value,seller_count,
 latest_review_score,latest_review_id,payment_delta,
 order_status='delivered' AS is_delivered,
 order_approved_at IS NOT NULL AS is_approved,
 -- Invalid/missing intervals are NULL, never zero.
 CASE WHEN order_status='delivered' AND order_delivered_customer_date >= order_purchase_timestamp
 THEN epoch(order_delivered_customer_date-order_purchase_timestamp)/86400.0 END AS delivery_days,
 CASE WHEN order_approved_at >= order_purchase_timestamp
 THEN epoch(order_approved_at-order_purchase_timestamp)/3600.0 END AS approval_hours,
 CASE WHEN order_delivered_carrier_date >= order_purchase_timestamp
 THEN epoch(order_delivered_carrier_date-order_purchase_timestamp)/86400.0 END AS purchase_to_ship_days,
 CASE WHEN order_status='delivered' AND order_delivered_customer_date >= order_purchase_timestamp
 AND order_estimated_delivery_date IS NOT NULL
 THEN order_delivered_customer_date::DATE > order_estimated_delivery_date::DATE END AS is_late,
 CASE WHEN order_status='delivered' AND order_delivered_customer_date >= order_purchase_timestamp
 AND order_estimated_delivery_date IS NOT NULL
 THEN greatest(date_diff('day',order_estimated_delivery_date::DATE,order_delivered_customer_date::DATE),0) END AS delay_days,
 (order_delivered_carrier_date < order_approved_at OR
  order_delivered_customer_date < order_delivered_carrier_date) IS TRUE AS has_event_sequence_issue
FROM int_orders;
-- Grain: (order_id, order_item_id). Unit price is item GMV, no quantity multiplication.
CREATE OR REPLACE TABLE fact_order_items AS
SELECT i.order_id,i.order_item_id,i.product_id,i.seller_id,o.customer_id,
 o.purchase_date,o.order_status,o.is_delivered,i.shipping_limit_date,
 i.price AS item_value,i.freight_value
FROM stg_order_items i JOIN fact_orders o USING(order_id);
-- Grain: (order_id, payment_sequential); installments is a count, not a multiplier.
CREATE OR REPLACE TABLE fact_payments AS
SELECT p.order_id,p.payment_sequential,p.payment_type,p.payment_installments,p.payment_value,
 o.customer_id,o.purchase_date,o.is_delivered
FROM stg_payments p JOIN fact_orders o USING(order_id);
-- Grain: (order_id, review_id); source_row retained for traceability.
CREATE OR REPLACE TABLE fact_reviews AS
SELECT r.*,o.customer_id,o.purchase_date,o.is_delivered,
 r.review_id=o.latest_review_id AS is_latest_for_order
FROM stg_reviews r JOIN fact_orders o USING(order_id);
-- Associative fact: one seller per order; order CX cannot be assigned causally to a seller.
CREATE OR REPLACE TABLE fact_order_sellers AS
WITH items AS (
 SELECT order_id,seller_id,sum(item_value) AS item_value,sum(freight_value) AS freight_value
 FROM fact_order_items GROUP BY 1,2
)
SELECT i.*,o.customer_id,o.purchase_date,o.is_delivered,o.is_late,
 o.delivery_days,o.latest_review_score,o.seller_count
FROM items i JOIN fact_orders o USING(order_id);
CREATE OR REPLACE TABLE fact_targets AS SELECT * FROM ext_targets;
