-- Grain: one source row. Strict casting is preceded by Python schema validation.
CREATE OR REPLACE TABLE stg_geolocation AS
SELECT source_row,
lpad(nullif(trim("geolocation_zip_code_prefix"), ''), 5, '0') AS "geolocation_zip_code_prefix",
CAST(nullif(trim("geolocation_lat"), '') AS DOUBLE) AS "geolocation_lat",
CAST(nullif(trim("geolocation_lng"), '') AS DOUBLE) AS "geolocation_lng",
lower(nullif(trim("geolocation_city"), '')) AS "geolocation_city",
upper(nullif(trim("geolocation_state"), '')) AS "geolocation_state"
FROM raw_geolocation;
