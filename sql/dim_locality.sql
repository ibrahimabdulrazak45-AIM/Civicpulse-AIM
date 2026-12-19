-- Owner: Bhumika Gandhi
-- dim_locality: the 8 real localities, built from the seed map of the 10 raw spellings.
-- Grain: one row per locality_code.
CREATE OR REPLACE TABLE map_locality AS
SELECT UPPER(TRIM(raw_value)) AS raw_value, locality_code, locality_name
FROM read_csv('seeds/map_locality.csv', header = true, all_varchar = true);

CREATE OR REPLACE TABLE dim_locality AS
SELECT DISTINCT locality_code, locality_name
FROM map_locality
ORDER BY locality_code;
