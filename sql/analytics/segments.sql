-- Grain: customer_unique_id; observed delivered transactions only.
CREATE OR REPLACE TABLE analysis_customer_segments AS
WITH base AS (
 SELECT customer_unique_id,count(*) AS orders,sum(item_value) AS gmv,
 min(purchase_date) AS first_purchase,max(purchase_date) AS last_purchase
 FROM fact_orders WHERE is_delivered GROUP BY 1
)
SELECT *,CASE WHEN orders>1 THEN 'Observed repeat' ELSE 'Observed single purchase' END AS segment
FROM base;
-- LEAD reveals observed interpurchase intervals without inventing churn.
CREATE OR REPLACE TABLE analysis_repeat_intervals AS
SELECT order_id,customer_unique_id,purchase_date,
 lead(purchase_date) OVER(PARTITION BY customer_unique_id ORDER BY purchase_date,order_id) AS next_purchase_date
FROM fact_orders WHERE is_delivered;
