-- Owner: Bhumika Gandhi
-- stg_complaints: typed, standardised complaints used by the findings report.
-- Grain: one row per complaint (comp_no). Source: aravali_estates/data/processed/complaints_cleaned.csv
-- (duplicates and rejects already set aside; no CONSUMER or MOBILE columns).
-- Parses the 3 REG_DT/CLOSE_DT formats, maps type, zone and locality through the seeds, and drops rows
-- whose CLOSE_DT is earlier than REG_DT (reason CLOSE_BEFORE_REG in the design doc).
CREATE OR REPLACE MACRO parse_ts(v) AS COALESCE(
    try_strptime(v, '%d-%m-%Y %H:%M'),
    try_strptime(v, '%d/%m/%y %I:%M %p'),
    try_strptime(v, '%Y-%m-%dT%H:%M:%S'));

CREATE OR REPLACE TABLE stg_complaints AS
WITH r AS (SELECT * FROM read_csv(getvariable('src_csv'), header = true, all_varchar = true))
SELECT
    r.COMP_NO                                  AS comp_no,
    parse_ts(r.REG_DT)                         AS reg_ts,
    parse_ts(r.CLOSE_DT)                       AS close_ts,
    COALESCE(mt.type_code, 'UNMAPPED')         AS type_code,
    COALESCE(mz.zone_code, 'UNALLOC')          AS zone_code,
    UPPER(r.STATUS)                            AS status,
    r.SOURCE                                   AS source,
    ml.locality_code
FROM r
LEFT JOIN map_complaint_type mt ON mt.raw_value = UPPER(TRIM(r.COMP_TYPE))
LEFT JOIN map_zone mz           ON mz.raw_value = UPPER(TRIM(r.ZONE))
LEFT JOIN map_locality ml       ON ml.raw_value = UPPER(TRIM(r.LOCALITY))
WHERE parse_ts(r.REG_DT) IS NOT NULL
  AND (parse_ts(r.CLOSE_DT) IS NULL OR parse_ts(r.CLOSE_DT) >= parse_ts(r.REG_DT));
