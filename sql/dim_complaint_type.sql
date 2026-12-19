-- Owner: Bhumika Gandhi
-- dim_complaint_type: the complaint types KJSL recognises, with the time allowed and the clock each one runs on.
-- Grain: one row per type_code per validity period (valid_from, valid_to), so a target change is a new row, not a code change.
-- Source: seeds/complaint_type.csv. BILLING (rule 4) and TANKER (open point 5) have in_measures = false.
CREATE OR REPLACE TABLE dim_complaint_type AS
SELECT
    type_code,
    type_name,
    TRY_CAST(NULLIF(time_allowed_hrs, '') AS INTEGER) AS time_allowed_hrs,
    NULLIF(clock, '')                                 AS clock,       -- WORKING or 24X7
    CAST(in_measures AS BOOLEAN)                      AS in_measures,
    CAST(valid_from AS DATE)                          AS valid_from,
    CAST(valid_to   AS DATE)                          AS valid_to
FROM read_csv('seeds/complaint_type.csv', header = true, all_varchar = true);

-- map_complaint_type: raw COMP_TYPE spelling to type_code. Grain: one row per raw spelling (upper-cased, trimmed).
CREATE OR REPLACE TABLE map_complaint_type AS
SELECT UPPER(TRIM(raw_value)) AS raw_value, type_code
FROM read_csv('seeds/map_complaint_type.csv', header = true, all_varchar = true);
