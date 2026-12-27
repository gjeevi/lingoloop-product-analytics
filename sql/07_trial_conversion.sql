-- Superset dataset: trial_conversion
-- Database: lingoloop (PostgreSQL)

WITH activation AS (
    SELECT u.user_id, COUNT(e.event_id) AS lessons_first_7d
    FROM users u
    LEFT JOIN events e
        ON e.user_id = u.user_id
       AND e.event_name = 'lesson_completed'
       AND e.event_at < u.signup_at + INTERVAL '7 days'
    GROUP BY u.user_id
)
SELECT
    s.subscription_id,
    s.user_id,
    u.channel,
    s.status,
    COALESCE(s.plan, 'no plan') AS plan,
    s.price_usd,
    CASE WHEN s.status IN ('active', 'cancelled') THEN 1 ELSE 0 END AS converted,
    CASE WHEN a.lessons_first_7d >= 3 THEN 'Activated' ELSE 'Not activated' END AS segment
FROM subscriptions s
JOIN users u      ON u.user_id = s.user_id
JOIN activation a ON a.user_id = s.user_id
WHERE s.status <> 'trial_active';
