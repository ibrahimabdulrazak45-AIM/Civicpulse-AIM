-- Owner: Bhumika Gandhi
-- fact_complaint: every accepted complaint with its clock, time allowed and whether it closed within time.
-- Grain: one row per complaint (comp_no). Built from stg_complaints after duplicates and rejects are set aside.
-- Month = month of registration (rule 1). Clock stop = close_ts until open point 1 is answered (RESOLVED_DT not trusted).
-- due_ts: 24X7 types add the hours on the clock; WORKING types use working_due_ts() from dim_date.sql.
-- Open complaints are measured up to the as-of time set in the build (variable as_of_ts).
CREATE OR REPLACE TABLE fact_complaint AS
WITH base AS (
    SELECT
        s.comp_no,
        s.reg_ts,
        CAST(s.reg_ts AS DATE)                AS reg_date,
        strftime(s.reg_ts, '%Y-%m')           AS reg_month,
        s.close_ts                            AS stop_ts,
        s.type_code, s.zone_code, s.locality_code, s.source, s.status,
        (s.close_ts IS NULL)                  AS is_open,
        COALESCE(s.close_ts, getvariable('as_of_ts')) AS measure_end,
        t.time_allowed_hrs, t.clock,
        COALESCE(t.in_measures, false)        AS in_measures
    FROM stg_complaints s
    LEFT JOIN dim_complaint_type t
           ON t.type_code = s.type_code
          AND CAST(s.reg_ts AS DATE) BETWEEN t.valid_from AND COALESCE(t.valid_to, DATE '9999-12-31')
),
-- Working minutes between reg_ts and measure_end: overlap of the interval with each working day's 10:00-17:30 window.
working AS (
    SELECT b.comp_no,
           SUM(GREATEST(0, date_diff('second',
                 GREATEST(b.reg_ts, d.work_start),
                 LEAST(b.measure_end, d.work_end)))) / 3600.0 AS working_hrs
    FROM base b
    JOIN dim_date d
      ON d.date BETWEEN CAST(b.reg_ts AS DATE) AND CAST(b.measure_end AS DATE)
     AND d.is_working_day
    WHERE b.clock = 'WORKING'
    GROUP BY b.comp_no
)
SELECT
    b.comp_no, b.reg_ts, b.reg_date, b.reg_month, b.stop_ts,
    b.type_code, b.zone_code, b.locality_code, b.source, b.status, b.is_open,
    date_diff('second', b.reg_ts, b.measure_end) / 3600.0 AS hours_elapsed,
    CASE WHEN b.clock = 'WORKING' THEN COALESCE(w.working_hrs, 0)
         WHEN b.clock = '24X7'    THEN date_diff('second', b.reg_ts, b.measure_end) / 3600.0
    END                                                   AS hours_counted,
    b.time_allowed_hrs,
    CASE WHEN b.clock = '24X7'    THEN b.reg_ts + to_hours(b.time_allowed_hrs)
         WHEN b.clock = 'WORKING' THEN working_due_ts(b.reg_ts, b.time_allowed_hrs)  -- working-hours calendar, skips holidays
    END                                                   AS due_ts,
    CASE WHEN b.time_allowed_hrs IS NULL OR b.is_open THEN NULL
         ELSE (CASE WHEN b.clock = 'WORKING' THEN COALESCE(w.working_hrs, 0)
                    ELSE date_diff('second', b.reg_ts, b.measure_end) / 3600.0 END) <= b.time_allowed_hrs
    END                                                   AS within_time,
    CAST(NULL AS VARCHAR)                                 AS incident_id,   -- filled by fact_incident.sql
    b.in_measures
FROM base b
LEFT JOIN working w USING (comp_no);
