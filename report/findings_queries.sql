-- Owner: Bhumika Gandhi
-- Stored queries behind every number in report/findings.md. Run after sql/build steps and report/stg_complaints.sql.
-- Scope: LEAKAGE complaints registered 1 Nov 2025 to 31 Oct 2026, time allowed 24 working hours (10:00-17:30, Mon-Sat,
-- excluding MP public holidays). "Late" = closed after due_ts, or still open past due_ts at the as-of time (31 Oct 2026 23:59).

-- Q1: late share by zone, complaints and incidents (charts 1 and 2, zone table)
CREATE OR REPLACE VIEW q1_zone_late AS
WITH c AS (
    SELECT zone_code, COUNT(*) AS complaints,
           COUNT(*) FILTER (WHERE stop_ts IS NOT NULL) AS closed,
           COUNT(*) FILTER (WHERE (stop_ts IS NOT NULL AND stop_ts > due_ts)
                               OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))) AS late,
           MEDIAN(hours_counted) FILTER (WHERE stop_ts IS NOT NULL) AS median_working_hrs,
           QUANTILE_CONT(hours_counted, 0.9) FILTER (WHERE stop_ts IS NOT NULL) AS p90_working_hrs
    FROM fact_complaint WHERE type_code = 'LEAKAGE' GROUP BY zone_code),
i AS (
    SELECT zone_code, COUNT(*) AS incidents,
           COUNT(*) FILTER (WHERE (stop_ts IS NOT NULL AND stop_ts > due_ts)
                               OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))) AS late_incidents
    FROM fact_incident WHERE type_code = 'LEAKAGE' GROUP BY zone_code)
SELECT c.*, ROUND(100.0 * late / complaints, 1) AS late_pct,
       i.incidents, i.late_incidents, ROUND(100.0 * late_incidents / incidents, 1) AS late_incident_pct
FROM c JOIN i USING (zone_code)
ORDER BY late_pct DESC;

-- Q2: monthly late share for every zone (supporting detail for section 3.2)
CREATE OR REPLACE VIEW q2_month_zone AS
SELECT reg_month, zone_code, COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) FILTER (WHERE (stop_ts IS NOT NULL AND stop_ts > due_ts)
                     OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))) / COUNT(*), 1) AS late_pct
FROM fact_complaint WHERE type_code = 'LEAKAGE'
GROUP BY ALL ORDER BY reg_month, zone_code;

-- Q3: leakage complaints still open and overdue at 31 Oct 2026, by zone (chart 4)
CREATE OR REPLACE VIEW q3_open_overdue AS
SELECT zone_code, unit, open_at_end_of_day AS open, overdue_at_end_of_day AS overdue
FROM daily_zone_type
WHERE type_code = 'LEAKAGE' AND date = DATE '2026-10-31'
ORDER BY unit, overdue DESC;

-- Q4: how late, for late closed complaints: working hours past due, by zone (chart 5)
CREATE OR REPLACE VIEW q4_how_late AS
SELECT zone_code,
       COUNT(*) AS late_closed,
       COUNT(*) FILTER (WHERE hours_counted - time_allowed_hrs <= 7.5)  AS within_1_day_late,
       COUNT(*) FILTER (WHERE hours_counted - time_allowed_hrs >  7.5)  AS over_1_day_late,
       ROUND(MEDIAN(hours_counted - time_allowed_hrs), 1)             AS median_hrs_late
FROM fact_complaint
WHERE type_code = 'LEAKAGE' AND stop_ts IS NOT NULL AND stop_ts > due_ts
GROUP BY zone_code ORDER BY median_hrs_late DESC;

-- Q5: overall totals (first paragraph)
CREATE OR REPLACE VIEW q5_totals AS
SELECT COUNT(*) AS complaints,
       COUNT(*) FILTER (WHERE (stop_ts IS NOT NULL AND stop_ts > due_ts)
                           OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))) AS late,
       (SELECT COUNT(*) FROM fact_incident WHERE type_code = 'LEAKAGE') AS incidents,
       (SELECT COUNT(*) FROM fact_incident WHERE type_code = 'LEAKAGE'
          AND ((stop_ts IS NOT NULL AND stop_ts > due_ts) OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts')))) AS late_incidents
FROM fact_complaint WHERE type_code = 'LEAKAGE';

-- Q6: monthly late share for Zone 4, Zone 9 and all other zones together (chart 3)
CREATE OR REPLACE VIEW q6_month_group AS
SELECT reg_month,
       CASE WHEN zone_code IN ('Z04', 'Z09') THEN zone_code ELSE 'Other zones' END AS zone_group,
       COUNT(*) AS complaints,
       ROUND(100.0 * COUNT(*) FILTER (WHERE (stop_ts IS NOT NULL AND stop_ts > due_ts)
                     OR (stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))) / COUNT(*), 1) AS late_pct
FROM fact_complaint WHERE type_code = 'LEAKAGE'
GROUP BY ALL ORDER BY reg_month, zone_group;

-- Q7: late complaints split into closed late and still open past due (first paragraph, recommendation 2)
CREATE OR REPLACE VIEW q7_late_split AS
SELECT COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts > due_ts)                         AS closed_late,
       COUNT(*) FILTER (WHERE stop_ts IS NULL AND due_ts < getvariable('as_of_ts'))             AS open_overdue,
       COUNT(*) FILTER (WHERE stop_ts IS NULL AND due_ts < getvariable('as_of_ts')
                          AND reg_ts < getvariable('as_of_ts') - INTERVAL 30 DAY)               AS open_overdue_over_30d
FROM fact_complaint WHERE type_code = 'LEAKAGE';

-- Q8: leakage by zone in the columns of KJSL's monthly return (report section 3.5)
-- Registered = Within time + Late + Pending. Late = closed after due_ts. Pending = still open at the as-of time
-- (on time or not). % within time = Within time / Registered, as on the client's form.
CREATE OR REPLACE VIEW q8_return_terms AS
SELECT zone_code,
       COUNT(*)                                                      AS registered,
       COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts <= due_ts) AS within_time,
       COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts >  due_ts) AS late,
       COUNT(*) FILTER (WHERE stop_ts IS NULL)                       AS pending,
       ROUND(100.0 * COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts <= due_ts) / COUNT(*)) AS pct_within_time
FROM fact_complaint WHERE type_code = 'LEAKAGE'
GROUP BY ALL
UNION ALL
SELECT 'ALL', COUNT(*),
       COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts <= due_ts),
       COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts >  due_ts),
       COUNT(*) FILTER (WHERE stop_ts IS NULL),
       ROUND(100.0 * COUNT(*) FILTER (WHERE stop_ts IS NOT NULL AND stop_ts <= due_ts) / COUNT(*))
FROM fact_complaint WHERE type_code = 'LEAKAGE'
ORDER BY pct_within_time;
