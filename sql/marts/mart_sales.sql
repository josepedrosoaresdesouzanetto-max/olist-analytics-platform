-- Grain: purchase month × category × buyer state. Distinct orders NOT additive across categories.
CREATE OR REPLACE TABLE mart_sales AS
SELECT date_trunc('month',i.purchase_date)::DATE AS month,p.category_key,c.state_code,
 count(DISTINCT i.order_id) AS orders,count(*) AS items,sum(i.item_value) AS gmv,
 sum(i.freight_value) AS freight
FROM fact_order_items i JOIN dim_product p USING(product_id)
JOIN dim_customer c USING(customer_id)
WHERE i.is_delivered GROUP BY 1,2,3;
