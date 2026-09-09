-- Grain: purchase month × buyer state; ratios calculated from additive components.
CREATE OR REPLACE TABLE mart_logistics AS
SELECT date_trunc('month',o.purchase_date)::DATE AS month,o.state_code,g.region,
 count(*) AS delivered_orders,count(is_late) AS eligible_orders,
 count(*) FILTER(WHERE is_late) AS late_orders,
 sum(delivery_days) AS delivery_days_sum,count(delivery_days) AS delivery_days_count,
 avg(delivery_days) AS average_delivery_days,
 avg(delay_days) FILTER(WHERE is_late) AS average_delay_late_only,
 sum(freight_value) AS freight,sum(item_value) AS gmv,
 avg(approval_hours) AS average_approval_hours,
 avg(purchase_to_ship_days) AS average_purchase_to_ship_days,
 count(*) FILTER(WHERE is_late)::DOUBLE/nullif(count(is_late),0) AS late_rate
FROM fact_orders o JOIN dim_geography g USING(state_code)
WHERE is_delivered GROUP BY 1,2,3;
