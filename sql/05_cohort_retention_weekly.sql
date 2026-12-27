-- Superset dataset: cohort_retention_weekly
-- Database: lingoloop (PostgreSQL)

WITH cohorts AS (
    SELECT
        user_id,
        signup_at::date AS signup_date,
        TO_CHAR(DATE_TRUNC('month', signup_at), 'YYYY-MM') AS cohort_month
    FROM users
),
active_weeks AS (
    SELECT DISTINCT
        s.user_id,
        (s.started_at::date - c.signup_date) / 7 AS week_number
    FROM sessions s
    JOIN cohorts c ON c.user_id = s.user_id
),
weeks AS (
    SELECT generate_series(0, 12) AS week_number
)
SELECT
    c.cohort_month,
    w.week_number,
    COUNT(*)         AS cohort_users,
    COUNT(a.user_id) AS retained_users
FROM weeks w
JOIN cohorts c
    ON c.signup_date + (w.week_number * 7 + 6) <= DATE '2026-12-21'
LEFT JOIN active_weeks a
    ON a.user_id = c.user_id
   AND a.week_number = w.week_number
GROUP BY c.cohort_month, w.week_number
ORDER BY c.cohort_month, w.week_number;
