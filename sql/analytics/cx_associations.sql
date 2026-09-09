-- Descriptive Pearson correlation treats ordinal scores numerically. No causal interpretation.
CREATE OR REPLACE TABLE analysis_cx_associations AS
SELECT 'freight vs review' AS association,count(*) AS paired_orders,corr(freight_value,review_score) AS pearson_r
FROM mart_customer_experience WHERE freight_value IS NOT NULL AND review_score IS NOT NULL
UNION ALL
SELECT 'delivery days vs review',count(*),corr(delivery_days,review_score)
FROM mart_customer_experience WHERE delivery_days IS NOT NULL AND review_score IS NOT NULL
UNION ALL
SELECT 'delay days vs review',count(*),corr(delay_days,review_score)
FROM mart_customer_experience WHERE delay_days IS NOT NULL AND review_score IS NOT NULL;
CREATE OR REPLACE TABLE analysis_cx_groups AS
SELECT delivery_group,count(*) AS orders,count(review_score) AS reviewed_orders,
 avg(review_score) AS average_review,
 count(*) FILTER(WHERE review_score<=2)::DOUBLE/nullif(count(review_score),0) AS negative_review_rate,
 stddev_samp(review_score)/sqrt(count(review_score)) AS review_standard_error
FROM mart_customer_experience GROUP BY 1;
CREATE OR REPLACE TABLE analysis_payment_methods AS
SELECT payment_type,count(*) AS payment_records,count(DISTINCT order_id) AS orders,
 sum(payment_value) AS paid_value,avg(payment_value) AS average_payment,
 avg(nullif(payment_installments,0)) AS average_installments_known
FROM fact_payments GROUP BY 1;
