-- Owner: Bhumika Gandhi
-- dim_zone: the operating zones Z01 to Z12, plus UNALLOC for blank zones (rule 5) and Z07A/Z07B held under parent Z07.
-- Grain: one row per zone_code.
CREATE OR REPLACE TABLE dim_zone AS
SELECT zone_code, zone_name, NULLIF(parent_zone_code, '') AS parent_zone_code
FROM read_csv('seeds/zone.csv', header = true, all_varchar = true);

-- map_zone: raw ZONE spelling to zone_code. Grain: one row per raw spelling (upper-cased, trimmed). Blank maps to UNALLOC in staging.
CREATE OR REPLACE TABLE map_zone AS
SELECT UPPER(TRIM(raw_value)) AS raw_value, zone_code
FROM read_csv('seeds/map_zone.csv', header = true, all_varchar = true);
