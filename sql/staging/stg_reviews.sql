-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_reviews AS
SELECT source_row,
lower(nullif(trim("review_id"), '')) AS "review_id",
lower(nullif(trim("order_id"), '')) AS "order_id",
CAST(nullif(trim("review_score"), '') AS INTEGER) AS "review_score",
nullif(trim("review_comment_title"), '') AS "review_comment_title",
nullif(trim("review_comment_message"), '') AS "review_comment_message",
CAST(nullif(trim("review_creation_date"), '') AS TIMESTAMP) AS "review_creation_date",
CAST(nullif(trim("review_answer_timestamp"), '') AS TIMESTAMP) AS "review_answer_timestamp"
FROM raw_reviews;
