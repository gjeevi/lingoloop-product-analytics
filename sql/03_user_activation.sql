-- Superset dataset: user_activation
-- Database: lingoloop (PostgreSQL)

SELECT
    u.user_id,
    u.signup_at,
    u.channel,
    u.device,
    u.notifications_enabled,
    COUNT(e.event_id) AS lessons_first_7d,
    CASE WHEN COUNT(e.event_id) >= 3 THEN 1 ELSE 0 END AS is_activated
FROM users u
LEFT JOIN events e
    ON  e.user_id = u.user_id
    AND e.event_name = 'lesson_completed'
    AND e.event_at < u.signup_at + INTERVAL '7 days'
GROUP BY u.user_id, u.signup_at, u.channel, u.device, u.notifications_enabled
ORDER BY u.user_id;
