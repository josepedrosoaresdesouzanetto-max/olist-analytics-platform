-- Observed repeat purchases only: public sample is not a complete customer history.
-- Grain: first observed delivered-purchase month × age in months; unobserved future is omitted.
CREATE OR REPLACE TABLE analysis_cohorts AS
WITH purchases AS (
 SELECT DISTINCT customer_unique_id,date_trunc('month',purchase_date)::DATE AS month
 FROM fact_orders WHERE is_delivered AND purchase_date <= DATE '{{comparable_end}}'
), firsts AS (
 SELECT customer_unique_id,min(month) AS cohort FROM purchases GROUP BY 1
), sizes AS (SELECT cohort,count(*) AS cohort_size FROM firsts GROUP BY 1),
grid AS (
 SELECT s.*,age, (cohort + age*INTERVAL '1 month')::DATE AS observed_month
 FROM sizes s,range(0,36) ages(age)
 WHERE cohort >= DATE '{{comparable_start}}' AND last_day(cohort+age*INTERVAL '1 month')<=DATE '{{comparable_end}}'
), activity AS (
 SELECT f.cohort,date_diff('month',f.cohort,p.month) AS age,count(*) AS active_customers
 FROM purchases p JOIN firsts f USING(customer_unique_id) GROUP BY 1,2
)
SELECT g.*,coalesce(a.active_customers,0) AS active_customers,
 coalesce(a.active_customers,0)::DOUBLE/g.cohort_size AS observed_repeat_rate
FROM grid g LEFT JOIN activity a USING(cohort,age);
