-- One purchase month, calendar spine includes months with zero orders.
CREATE OR REPLACE TABLE mart_executive AS
WITH months AS (
 SELECT DISTINCT date_trunc('month',date)::DATE AS month FROM dim_date
 WHERE date BETWEEN (SELECT min(purchase_date) FROM fact_orders) AND (SELECT max(purchase_date) FROM fact_orders)
), agg AS (
 SELECT date_trunc('month',purchase_date)::DATE AS month,count(*) AS orders,
 count(*) FILTER(WHERE is_delivered) AS delivered_orders,
 count(*) FILTER(WHERE is_approved) AS approved_orders,
 count(DISTINCT customer_unique_id) FILTER(WHERE is_delivered) AS customers,
 sum(item_value) FILTER(WHERE is_delivered) AS gmv,
 sum(freight_value) FILTER(WHERE is_delivered) AS freight,
 sum(item_count) FILTER(WHERE is_delivered) AS items,
 count(is_late) AS logistics_eligible,count(*) FILTER(WHERE is_late) AS late_orders,
 avg(latest_review_score) FILTER(WHERE is_delivered) AS average_review,
 avg(delivery_days) AS average_delivery_days
 FROM fact_orders GROUP BY 1
), base AS (
 SELECT m.month,coalesce(a.orders,0) AS orders,coalesce(delivered_orders,0) AS delivered_orders,
 coalesce(approved_orders,0) AS approved_orders,coalesce(customers,0) AS customers,
 coalesce(gmv,0) AS gmv,coalesce(freight,0) AS freight,coalesce(items,0) AS items,
 coalesce(logistics_eligible,0) AS logistics_eligible,coalesce(late_orders,0) AS late_orders,
 average_review,average_delivery_days,
 m.month >= DATE '{{comparable_start}}' AND last_day(m.month)<= DATE '{{comparable_end}}' AS comparable_month
 FROM months m LEFT JOIN agg a USING(month)
)
SELECT *,gmv/nullif(delivered_orders,0) AS average_order_value,
 1.0-late_orders::DOUBLE/nullif(logistics_eligible,0) AS on_time_rate,
 CASE WHEN comparable_month AND lag(comparable_month) OVER(ORDER BY month)
 THEN gmv/nullif(lag(gmv) OVER(ORDER BY month),0)-1 END AS mom_growth,
 CASE WHEN comparable_month AND lag(comparable_month,12) OVER(ORDER BY month)
 THEN gmv/nullif(lag(gmv,12) OVER(ORDER BY month),0)-1 END AS yoy_growth,
 CASE WHEN comparable_month AND lag(comparable_month,2) OVER(ORDER BY month)
 THEN avg(gmv) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) END AS rolling_3m_gmv
FROM base;
