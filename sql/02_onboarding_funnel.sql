-- Superset dataset: onboarding_funnel
-- Database: lingoloop (PostgreSQL)

WITH funnel AS (
    SELECT
        step_number,
        step_name,
        COUNT(DISTINCT user_id) AS users
    FROM onboarding_steps
    GROUP BY step_number, step_name
)
SELECT
    step_number,
    step_name,
    users,
    ROUND(100.0 * users / FIRST_VALUE(users) OVER (ORDER BY step_number), 1) AS pct_of_signups,
    ROUND(100.0 * users / LAG(users) OVER (ORDER BY step_number), 1)         AS step_conversion_pct
FROM funnel
ORDER BY step_number;
