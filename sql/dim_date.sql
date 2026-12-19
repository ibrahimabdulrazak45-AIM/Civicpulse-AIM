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
