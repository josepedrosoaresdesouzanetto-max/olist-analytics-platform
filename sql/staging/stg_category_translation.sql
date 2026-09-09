-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_category_translation AS
SELECT source_row,
nullif(trim("﻿product_category_name"), '') AS "﻿product_category_name",
lower(nullif(trim("product_category_name_english"), '')) AS "product_category_name_english"
FROM raw_category_translation;
