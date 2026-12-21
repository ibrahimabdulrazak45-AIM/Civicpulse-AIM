-- Owner: Bhumika Gandhi
-- fact_incident: groups complaints about the same event (e.g. one burst main) into one incident (R15).
-- Grain: one row per incident.
-- Rule (documented choice): same type_code, zone_code and locality_code, and registered within 6 hours of the
-- previous complaint in that group (rolling chain). Stop = last complaint closed (R17, pending open point 2).
-- Only complaints with in_measures = true are grouped.
CREATE OR REPLACE TABLE fact_incident AS
WITH ordered AS (
    SELECT comp_no, type_code, zone_code, locality_code, reg_ts, stop_ts,
           CASE WHEN lag(reg_ts) OVER w IS NULL
                  OR date_diff('minute', lag(reg_ts) OVER w, reg_ts) > 360
                THEN 1 ELSE 0 END AS new_chain
    FROM fact_complaint
    WHERE in_measures
    WINDOW w AS (PARTITION BY type_code, zone_code, locality_code ORDER BY reg_ts, comp_no)
),
chained AS (
    SELECT *, SUM(new_chain) OVER (PARTITION BY type_code, zone_code, locality_code
                                   ORDER BY reg_ts, comp_no ROWS UNBOUNDED PRECEDING) AS chain_no
    FROM ordered
),
grouped AS (
    SELECT type_code, zone_code, locality_code, chain_no,
           MIN(reg_ts)                   AS first_reg_ts,
           MAX(reg_ts)                   AS last_reg_ts,
           COUNT(*)                      AS complaint_count,
           CASE WHEN COUNT(stop_ts) = COUNT(*) THEN MAX(stop_ts) END AS stop_ts,  -- NULL while any complaint is open
           LIST(comp_no)                 AS comp_nos
    FROM chained
    GROUP BY ALL
)
SELECT
    g.type_code || '-' || g.zone_code || '-' || COALESCE(g.locality_code, 'NA') || '-'
        || strftime(g.first_reg_ts, '%Y%m%d%H%M') AS incident_id,
    g.type_code, g.zone_code, g.locality_code,
    g.first_reg_ts, g.last_reg_ts, g.complaint_count, g.stop_ts,
    (g.stop_ts IS NULL) AS is_open,
    CASE WHEN t.clock = '24X7'    THEN g.first_reg_ts + to_hours(t.time_allowed_hrs)
         WHEN t.clock = 'WORKING' THEN working_due_ts(g.first_reg_ts, t.time_allowed_hrs)
    END AS due_ts,
    CASE WHEN g.stop_ts IS NULL OR t.clock IS NULL THEN NULL
         WHEN t.clock = '24X7' THEN date_diff('second', g.first_reg_ts, g.stop_ts) / 3600.0 <= t.time_allowed_hrs
         ELSE (SELECT SUM(GREATEST(0, date_diff('second', GREATEST(g.first_reg_ts, d.work_start),
                                                LEAST(g.stop_ts, d.work_end)))) / 3600.0
               FROM dim_date d
               WHERE d.is_working_day
                 AND d.date BETWEEN CAST(g.first_reg_ts AS DATE) AND CAST(g.stop_ts AS DATE)) <= t.time_allowed_hrs
    END AS within_time,
    g.comp_nos
FROM grouped g
LEFT JOIN dim_complaint_type t
       ON t.type_code = g.type_code
      AND CAST(g.first_reg_ts AS DATE) BETWEEN t.valid_from AND COALESCE(t.valid_to, DATE '9999-12-31');

-- Write the incident back onto each complaint.
UPDATE fact_complaint f
SET incident_id = i.incident_id
FROM (SELECT incident_id, UNNEST(comp_nos) AS comp_no FROM fact_incident) i
WHERE f.comp_no = i.comp_no;
