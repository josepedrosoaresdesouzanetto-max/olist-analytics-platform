-- Tukey upper fences are diagnostic flags; no source/fact records removed.
CREATE OR REPLACE TABLE analysis_outliers AS
WITH thresholds AS (
 SELECT quantile_cont(item_value,0.75)+1.5*(quantile_cont(item_value,0.75)-quantile_cont(item_value,0.25)) AS value_fence,
 quantile_cont(freight_value,0.75)+1.5*(quantile_cont(freight_value,0.75)-quantile_cont(freight_value,0.25)) AS freight_fence,
 quantile_cont(delivery_days,0.75)+1.5*(quantile_cont(delivery_days,0.75)-quantile_cont(delivery_days,0.25)) AS delivery_fence
 FROM fact_orders WHERE is_delivered
)
SELECT order_id,item_value,freight_value,delivery_days,value_fence,freight_fence,delivery_fence,
 item_value>value_fence AS value_outlier,freight_value>freight_fence AS freight_outlier,
 delivery_days>delivery_fence AS delivery_outlier
FROM fact_orders CROSS JOIN thresholds
WHERE is_delivered AND (item_value>value_fence OR freight_value>freight_fence OR delivery_days>delivery_fence);
