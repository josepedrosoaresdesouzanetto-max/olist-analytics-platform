-- Grain: month × region. Simulated targets never presented as real corporate plans.
CREATE OR REPLACE TABLE mart_targets AS
WITH actual AS (
 SELECT date_trunc('month',o.purchase_date)::DATE AS month,g.region,sum(item_value) AS actual_gmv
 FROM fact_orders o JOIN dim_geography g USING(state_code) WHERE is_delivered GROUP BY 1,2
)
SELECT t.*,a.actual_gmv,
 CASE WHEN last_day(t.month)<=DATE '{{comparable_end}}' AND t.month>=DATE '{{comparable_start}}'
 THEN a.actual_gmv/nullif(t.target_gmv_brl,0) END AS attainment_simulated,
 t.month>=DATE '{{comparable_start}}' AND last_day(t.month)<=DATE '{{comparable_end}}' AS comparable_month
FROM fact_targets t LEFT JOIN actual a USING(month,region);
