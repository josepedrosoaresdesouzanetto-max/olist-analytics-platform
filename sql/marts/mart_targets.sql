-- Grain: target month x region x scenario. Historical coverage is audited before scenario ratios.
CREATE OR REPLACE TABLE analysis_month_coverage AS
WITH months AS (
 SELECT DISTINCT date_trunc('month',date)::DATE AS month FROM dim_date
 WHERE date BETWEEN (SELECT min(purchase_date) FROM fact_orders) AND (SELECT max(purchase_date) FROM fact_orders)
), obs AS (
 SELECT date_trunc('month',purchase_date)::DATE AS month,count(*) AS observed_orders,
 count(DISTINCT purchase_date) AS global_observed_days FROM fact_orders GROUP BY 1
)
SELECT m.month,coalesce(o.observed_orders,0) AS observed_orders,
 coalesce(o.global_observed_days,0) AS global_observed_days,day(last_day(m.month)) AS calendar_days,
 m.month>=(SELECT min(purchase_date) FROM fact_orders)
 AND last_day(m.month)<=(SELECT max(purchase_date) FROM fact_orders)
 AND coalesce(o.global_observed_days,0)=day(last_day(m.month)) AS calendar_coverage_sufficient
FROM months m LEFT JOIN obs o USING(month);

CREATE OR REPLACE TABLE mart_targets AS
WITH regional AS (
 SELECT date_trunc('month',o.purchase_date)::DATE AS month,g.region,
 sum(item_value) AS gmv,count(*) AS delivered_orders
 FROM fact_orders o JOIN dim_geography g USING(state_code) WHERE is_delivered GROUP BY 1,2
), checked AS (
 SELECT t.*,a.gmv AS actual_gmv,b.gmv AS recomputed_baseline_gmv,
 coalesce(b.delivered_orders,0) AS baseline_orders,
 c.global_observed_days,c.calendar_days,
 coalesce(c.calendar_coverage_sufficient AND b.delivered_orders >= {{baseline_min_orders}}
 AND b.gmv=t.baseline_gmv_brl,false) AS baseline_coverage_sufficient,
 CASE WHEN c.month IS NULL OR NOT c.calendar_coverage_sufficient THEN 'Partial or unobserved calendar'
 WHEN b.delivered_orders<{{baseline_min_orders}} OR b.delivered_orders IS NULL THEN 'Insufficient regional volume'
 WHEN b.gmv<>t.baseline_gmv_brl THEN 'Baseline does not reconcile'
 ELSE 'Eligible observed baseline' END AS baseline_coverage_reason,
 t.month>=DATE '{{comparable_start}}' AND last_day(t.month)<=DATE '{{comparable_end}}' AS comparable_month
 FROM fact_targets t LEFT JOIN regional a USING(month,region)
 LEFT JOIN regional b ON b.month=t.baseline_month AND b.region=t.region
 LEFT JOIN analysis_month_coverage c ON c.month=t.baseline_month
)
SELECT *,CASE WHEN comparable_month AND baseline_coverage_sufficient
 THEN actual_gmv/nullif(target_gmv_brl,0) END AS attainment_scenario
FROM checked;
