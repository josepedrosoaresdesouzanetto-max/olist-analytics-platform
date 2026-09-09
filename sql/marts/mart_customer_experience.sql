-- Grain: one delivered order; one latest review avoids response-volume weighting.
CREATE OR REPLACE TABLE mart_customer_experience AS
SELECT order_id,customer_id,purchase_date,state_code,latest_review_score AS review_score,
 is_late,delivery_days,delay_days,freight_value,item_value,
 CASE WHEN is_late IS NULL THEN 'Unknown' WHEN is_late THEN 'Late' ELSE 'On time' END AS delivery_group,
 CASE WHEN freight_value<10 THEN '01: <10' WHEN freight_value<25 THEN '02: 10-25'
 WHEN freight_value<50 THEN '03: 25-50' ELSE '04: >=50' END AS freight_band
FROM fact_orders WHERE is_delivered;
