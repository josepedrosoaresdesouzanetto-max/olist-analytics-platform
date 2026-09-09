-- Grain: category; reduce to order-category before attaching order experience.
CREATE OR REPLACE TABLE analysis_category_experience AS
WITH order_category AS (
 SELECT i.order_id,p.category_key,sum(i.item_value) AS gmv,sum(i.freight_value) AS freight,
 count(*) AS items FROM fact_order_items i JOIN dim_product p USING(product_id)
 WHERE i.is_delivered GROUP BY 1,2
)
SELECT c.category_key,count(*) AS orders,sum(c.items) AS items,sum(c.gmv) AS gmv,
 sum(c.freight) AS freight,avg(o.delivery_days) AS average_delivery_days,
 avg(o.latest_review_score) AS average_review,count(o.latest_review_score) AS reviewed_orders,
 count(*) FILTER(WHERE o.is_late)::DOUBLE/nullif(count(o.is_late),0) AS late_rate
FROM order_category c JOIN fact_orders o USING(order_id)
GROUP BY 1 HAVING count(*)>=30;
