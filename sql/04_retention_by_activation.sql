-- Superset dataset: retention_by_activation
-- Database: lingoloop (PostgreSQL)

WITH activation AS (
    SELECT u.user_id, u.signup_at, COUNT(e.event_id) AS lessons_first_7d
    FROM users u
    LEFT JOIN events e
        ON e.user_id = u.user_id
       AND e.event_name = 'lesson_completed'
       AND e.event_at < u.signup_at + INTERVAL '7 days'
    GROUP BY u.user_id, u.signup_at
),
learners AS (
    SELECT user_id, signup_at,
           CASE WHEN lessons_first_7d >= 3 THEN 'Activated' ELSE 'Not activated' END AS segment
    FROM activation
    WHERE lessons_first_7d >= 1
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
