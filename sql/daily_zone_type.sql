-- Owner: Bhumika Gandhi
-- daily_zone_type: daily counts per zone and type for trends and backlog (R9, R14), for complaints and for incidents.
-- Grain: one row per date, zone_code, type_code and unit (COMPLAINT or INCIDENT).
-- overdue uses due_ts from the fact tables, so WORKING types follow the working-hours calendar.
-- open_at_end_of_day = registered on or before the date and not stopped by 23:59:59 that day.
CREATE OR REPLACE TABLE daily_zone_type AS
WITH units AS (
    SELECT 'COMPLAINT' AS unit, type_code, zone_code, reg_ts AS start_ts, stop_ts,
           due_ts
    FROM fact_complaint f WHERE in_measures
    UNION ALL
    SELECT 'INCIDENT', i.type_code, i.zone_code, i.first_reg_ts, i.stop_ts, i.due_ts
    FROM fact_incident i
),
grid AS (
    SELECT d.date, k.zone_code, k.type_code, k.unit
    FROM dim_date d
    CROSS JOIN (SELECT DISTINCT zone_code, type_code, unit FROM units) k
    WHERE d.date BETWEEN (SELECT MIN(CAST(start_ts AS DATE)) FROM units)
                     AND CAST(getvariable('as_of_ts') AS DATE)
)
SELECT
    g.date, g.zone_code, g.type_code, g.unit,
    COUNT(*) FILTER (WHERE CAST(u.start_ts AS DATE) = g.date)                        AS opened,
    COUNT(*) FILTER (WHERE CAST(u.stop_ts  AS DATE) = g.date)                        AS closed,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1
                       AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1))           AS open_at_end_of_day,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1
                       AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1)
                       AND u.due_ts < g.date + 1)                                    AS overdue_at_end_of_day,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1 AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1)
                       AND date_diff('hour', u.start_ts, g.date + 1) <  24)          AS open_age_0_1d,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1 AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1)
                       AND date_diff('hour', u.start_ts, g.date + 1) BETWEEN 24 AND 71)  AS open_age_1_3d,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1 AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1)
                       AND date_diff('hour', u.start_ts, g.date + 1) BETWEEN 72 AND 167) AS open_age_3_7d,
    COUNT(*) FILTER (WHERE u.start_ts < g.date + 1 AND (u.stop_ts IS NULL OR u.stop_ts >= g.date + 1)
                       AND date_diff('hour', u.start_ts, g.date + 1) >= 168)         AS open_age_7d_plus
FROM grid g
LEFT JOIN units u
       ON u.zone_code = g.zone_code AND u.type_code = g.type_code AND u.unit = g.unit
      AND u.start_ts < g.date + 1
GROUP BY ALL
ORDER BY g.date, g.zone_code, g.type_code, g.unit;
