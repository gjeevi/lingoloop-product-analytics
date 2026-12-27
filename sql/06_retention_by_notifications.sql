-- Superset dataset: retention_by_notifications
-- Database: lingoloop (PostgreSQL)

WITH learners AS (
    SELECT
        u.user_id,
        u.signup_at,
        CASE WHEN u.notifications_enabled THEN 'Notifications ON'
             ELSE 'Notifications OFF' END AS segment
    FROM users u
    WHERE EXISTS (
        SELECT 1
        FROM onboarding_steps o
        WHERE o.user_id = u.user_id
          AND o.step_name = 'first_lesson_completed'
    )
),
active_days AS (
    SELECT DISTINCT s.user_id, s.started_at::date - l.signup_at::date AS day_n
    FROM sessions s
    JOIN learners l ON l.user_id = s.user_id
),
days AS (
    SELECT generate_series(1, 30) AS day_n
)
SELECT
    d.day_n,
    l.segment,
    COUNT(*)         AS eligible_users,
    COUNT(a.user_id) AS retained_users
FROM days d
JOIN learners l
    ON l.signup_at::date + d.day_n <= DATE '2026-12-21'
LEFT JOIN active_days a
    ON a.user_id = l.user_id AND a.day_n = d.day_n
GROUP BY d.day_n, l.segment
ORDER BY d.day_n, l.segment;
