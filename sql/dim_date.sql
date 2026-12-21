-- Owner: Bhumika Gandhi
-- dim_date: calendar for Nov 2025 to Dec 2027 with the working-hours clock (rule 3, R21).
-- Grain: one row per calendar date.
-- Working day = Monday to Saturday and not a public holiday (seeds/holidays.csv). Working hours 10:00 to 17:30.
CREATE OR REPLACE TABLE dim_date AS
WITH days AS (
    SELECT CAST(d AS DATE) AS date
    FROM range(DATE '2025-11-01', DATE '2028-01-01', INTERVAL 1 DAY) t(d)
),
hol AS (
    SELECT CAST(holiday_date AS DATE) AS date
    FROM read_csv('seeds/holidays.csv', header = true, all_varchar = true)
)
SELECT
    days.date,
    strftime(days.date, '%Y-%m')               AS year_month,
    dayname(days.date)                         AS weekday,
    (hol.date IS NOT NULL)                     AS is_holiday,
    (isodow(days.date) <= 6 AND hol.date IS NULL) AS is_working_day,
    days.date + TIME '10:00'                   AS work_start,
    days.date + TIME '17:30'                   AS work_end
FROM days
LEFT JOIN hol USING (date)
ORDER BY days.date;

-- working_due_ts(start_ts, hrs): the moment `hrs` working hours have passed after start_ts, counting only
-- 10:00-17:30 on working days from dim_date (skips Sundays and public holidays). Used for WORKING-clock due times.
CREATE OR REPLACE MACRO working_due_ts(start_ts, hrs) AS (
    SELECT arg_min(seg_start + to_seconds(CAST(need - (cum - avail) AS BIGINT)), date)
    FROM (
        SELECT date, seg_start, avail, need,
               SUM(avail) OVER (ORDER BY date) AS cum
        FROM (
            SELECT d.date,
                   GREATEST(start_ts, d.work_start)                                      AS seg_start,
                   GREATEST(0, date_diff('second', GREATEST(start_ts, d.work_start), d.work_end)) AS avail,
                   CAST(hrs * 3600 AS BIGINT)                                            AS need
            FROM dim_date d
            WHERE d.is_working_day
              AND d.date >= CAST(start_ts AS DATE)
              AND d.date <  CAST(start_ts AS DATE) + 120
        )
    )
    WHERE cum >= need AND avail > 0
);
