-- Grain: seller. Deterministic tie ordering; include seller that crosses 80%.
CREATE OR REPLACE TABLE analysis_pareto AS
SELECT seller_id,gmv,row_number() OVER(ORDER BY gmv DESC,seller_id) AS seller_position,
 count(*) OVER() AS total_sellers,
 sum(gmv) OVER(ORDER BY gmv DESC,seller_id ROWS UNBOUNDED PRECEDING)/sum(gmv) OVER() AS cumulative_gmv_share
FROM mart_sellers;
