-- Grain: one seller. At least configured delivered-order volume to rank.
CREATE OR REPLACE TABLE mart_sellers AS
WITH base AS (
 SELECT seller_id,count(*) AS delivered_orders,sum(item_value) AS gmv,
 sum(freight_value) AS freight,count(is_late) AS logistics_eligible,
 count(*) FILTER(WHERE is_late) AS late_orders,
 avg(delivery_days) AS average_delivery_days,
 count(latest_review_score) AS reviewed_orders,avg(latest_review_score) AS average_review,
 count(*) FILTER(WHERE seller_count>1) AS multi_seller_orders
 FROM fact_order_sellers WHERE is_delivered GROUP BY 1
), rates AS (
 SELECT *,late_orders::DOUBLE/nullif(logistics_eligible,0) AS late_rate,
 delivered_orders >= {{seller_min_orders}} AS volume_eligible FROM base
)
SELECT *,CASE WHEN volume_eligible AND reviewed_orders >= {{seller_min_orders}}
 AND logistics_eligible >= {{seller_min_orders}} THEN
 CASE WHEN late_rate > 0.15 OR average_review < 3.5 THEN 'Investigate' ELSE 'Monitor' END
 ELSE 'Insufficient volume' END AS operational_flag,
 CASE WHEN volume_eligible THEN rank() OVER(PARTITION BY volume_eligible ORDER BY gmv DESC) END AS gmv_rank
FROM rates;
