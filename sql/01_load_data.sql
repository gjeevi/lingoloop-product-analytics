-- Start fresh (safe to re-run)
DROP TABLE IF EXISTS events, sessions, onboarding_steps, subscriptions, users;

-- 1. One row per user
CREATE TABLE users (
    user_id               INTEGER PRIMARY KEY,
    signup_at             TIMESTAMP,
    channel               TEXT,
    device                TEXT,
    country               TEXT,
    age_group             TEXT,
    learning_goal         TEXT,
    notifications_enabled BOOLEAN
);

-- 2. One row per completed onboarding step
CREATE TABLE onboarding_steps (
    user_id       INTEGER,
    step_number   INTEGER,
    step_name     TEXT,
    completed_at  TIMESTAMP
);

-- 3. One row per app visit
CREATE TABLE sessions (
    session_id         INTEGER PRIMARY KEY,
    user_id            INTEGER,
    started_at         TIMESTAMP,
    ended_at           TIMESTAMP,
    lessons_completed  INTEGER
);

-- 4. One row per action inside a session
CREATE TABLE events (
    event_id    INTEGER PRIMARY KEY,
    session_id  INTEGER,
    user_id     INTEGER,
    event_name  TEXT,
    event_at    TIMESTAMP
);

-- 5. One row per free trial
CREATE TABLE subscriptions (
    subscription_id   INTEGER PRIMARY KEY,
    user_id           INTEGER,
    plan              TEXT,
    price_usd         NUMERIC(6,2),
    trial_started_at  TIMESTAMP,
    trial_ended_at    TIMESTAMP,
    status            TEXT,
    paid_started_at   TIMESTAMP,
    cancelled_at      TIMESTAMP
);

-- Fill the tables from the CSV files
COPY users            FROM '/tmp/lingoloop/users.csv'            WITH (FORMAT csv, HEADER true);
COPY onboarding_steps FROM '/tmp/lingoloop/onboarding_steps.csv' WITH (FORMAT csv, HEADER true);
COPY sessions         FROM '/tmp/lingoloop/sessions.csv'         WITH (FORMAT csv, HEADER true);
COPY events           FROM '/tmp/lingoloop/events.csv'           WITH (FORMAT csv, HEADER true);
COPY subscriptions    FROM '/tmp/lingoloop/subscriptions.csv'    WITH (FORMAT csv, HEADER true);

-- Indexes make queries on user_id much faster
CREATE INDEX idx_steps_user    ON onboarding_steps (user_id);
CREATE INDEX idx_sessions_user ON sessions (user_id);
CREATE INDEX idx_events_user   ON events (user_id);

-- Show row counts to confirm
SELECT 'users' AS table_name, COUNT(*) FROM users
UNION ALL SELECT 'onboarding_steps', COUNT(*) FROM onboarding_steps
UNION ALL SELECT 'sessions', COUNT(*) FROM sessions
UNION ALL SELECT 'events', COUNT(*) FROM events
UNION ALL SELECT 'subscriptions', COUNT(*) FROM subscriptions;