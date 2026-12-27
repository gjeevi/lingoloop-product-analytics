import random
import csv
from datetime import datetime, timedelta

random.seed(42)

# ---------------- SETTINGS ----------------
NUM_USERS = 20000
START_DATE = datetime(2026, 6, 1)               # first signup date
END_DATE = datetime(2026, 11, 30)               # last signup date
DATA_END = datetime(2026, 12, 21, 23, 59)       # last day of activity

CHANNELS = ["organic_search", "app_store", "paid_social", "referral", "influencer"]
CHANNEL_WEIGHTS = [24, 30, 24, 12, 10]

DEVICES = ["android", "ios", "web"]
DEVICE_WEIGHTS = [52, 42, 6]

COUNTRIES = ["US", "IN", "BR", "MX", "DE", "GB", "other"]
COUNTRY_WEIGHTS = [22, 18, 10, 7, 7, 6, 30]

AGE_GROUPS = ["18-24", "25-34", "35-44", "45+"]
AGE_WEIGHTS = [35, 33, 20, 12]

GOALS = ["travel", "career", "school", "fun"]
GOAL_WEIGHTS = [35, 30, 15, 20]

# ---------------- ONBOARDING FUNNEL ----------------
STEPS = ["account_created", "profile_completed", "goal_selected",
         "level_set", "first_lesson_completed"]

STEP_PROBABILITY = {
    "profile_completed": 0.87,
    "goal_selected": 0.90,
    "level_set": 0.65,
    "first_lesson_completed": 0.80,
}

# above 1.00 = better users, below 1.00 = worse users
CHANNEL_QUALITY = {
    "referral": 1.15,
    "organic_search": 1.05,
    "app_store": 1.00,
    "influencer": 0.93,
    "paid_social": 0.82,
}

# chance a user allows notifications (asked at goal_selected)
NOTIFICATION_CHANCE = {
    "android": 0.65,
    "ios": 0.45,
    "web": 0.20,
}


# ---------------- HELPER FUNCTIONS ----------------
def fmt(t):
    """Format a datetime for CSV; empty if there is no value."""
    if t is None:
        return ""
    return t.strftime("%Y-%m-%d %H:%M:%S")


def random_signup_time():
    total_days = (END_DATE - START_DATE).days
    day = random.randint(0, total_days)
    minute = random.randint(0, 24 * 60 - 1)
    return START_DATE + timedelta(days=day, minutes=minute)


def simulate_onboarding(signup_at, channel, device):
    steps_done = [("account_created", signup_at)]
    current_time = signup_at

    for step in STEPS[1:]:
        chance = STEP_PROBABILITY[step] * CHANNEL_QUALITY[channel]

        if step == "level_set" and device == "android":
            chance = chance * 0.90
        if step == "first_lesson_completed" and device == "web":
            chance = chance * 0.85

        chance = min(chance, 0.98)

        if random.random() < chance:
            current_time = current_time + timedelta(minutes=random.randint(1, 15))
            steps_done.append((step, current_time))
        else:
            break   # user drops out of the funnel

    return steps_done


def make_session(start_time):
    events = [("app_open", start_time)]
    current_time = start_time

    num_lessons = random.choices([0, 1, 2, 3], weights=[15, 50, 25, 10])[0]

    for lesson in range(num_lessons):
        current_time = current_time + timedelta(minutes=random.randint(4, 8))
        events.append(("lesson_completed", current_time))

    return events


def simulate_activity(signup_at, steps_done, channel, notifications):
    sessions = []

    # Day 0: the signup session
    first_session = [("app_open", signup_at)]
    completed_first_lesson = len(steps_done) == 5
    if completed_first_lesson:
        first_lesson_time = steps_done[-1][1]
        first_session.append(("lesson_completed", first_lesson_time))
    sessions.append(first_session)

    # users who didn't finish onboarding never come back
    if not completed_first_lesson:
        return sessions

    engagement = random.uniform(0.6, 1.4)
    lessons_in_first_week = 1
    activated = False
    total_days = (DATA_END - signup_at).days

    for day in range(1, total_days + 1):
        # 1) does the user quit today?
        churn_chance = 0.15 / (1 + day / 5) + 0.01
        churn_chance = churn_chance / CHANNEL_QUALITY[channel]
        if activated:
            churn_chance = churn_chance * 0.5     # PLANTED: activated users quit less
        if notifications:
            churn_chance = churn_chance * 0.8     # PLANTED: notifications help retention

        if random.random() < churn_chance:
            break

        # 2) if not, do they open the app today?
        active_chance = 0.55 * engagement
        if notifications:
            active_chance = active_chance + 0.10
        active_chance = min(active_chance, 0.95)

        if random.random() < active_chance:
            session_day = signup_at + timedelta(days=day)
            session_start = session_day.replace(hour=random.randint(7, 22),
                                                minute=random.randint(0, 59))
            session = make_session(session_start)
            sessions.append(session)

            for event_name, event_time in session:
                if event_name == "lesson_completed" and day < 7:
                    lessons_in_first_week = lessons_in_first_week + 1

            if lessons_in_first_week >= 3:
                activated = True

    return sessions


def simulate_subscription(signup_at, sessions):
    # the trial offer is shown on the 3rd visit
    if len(sessions) < 3:
        return None

    lessons_first_week = 0
    for session in sessions:
        for event_name, event_time in session:
            if event_name == "lesson_completed" and event_time < signup_at + timedelta(days=7):
                lessons_first_week = lessons_first_week + 1
    activated = lessons_first_week >= 3

    trial_chance = 0.15
    if activated:
        trial_chance = trial_chance * 2          # PLANTED: activated users try more
    if random.random() >= trial_chance:
        return None

    trial_start = sessions[2][0][1]
    trial_end = trial_start + timedelta(days=7)
    last_active = sessions[-1][-1][1]

    if trial_end > DATA_END:
        return [None, None, trial_start, trial_end, "trial_active", None, None]

    if last_active >= trial_end:
        convert_chance = 0.55
    else:
        convert_chance = 0.08
    if random.random() >= convert_chance:
        return [None, None, trial_start, trial_end, "trial_expired", None, None]

    if random.random() < 0.30:
        plan = "annual"
        price = 79.99
    else:
        plan = "monthly"
        price = 12.99

    churned = last_active < DATA_END - timedelta(days=14)
    if plan == "monthly":
        cancel_chance = 0.8
    else:
        cancel_chance = 0.3

    if churned and random.random() < cancel_chance:
        cancelled_at = max(last_active, trial_end) + timedelta(days=random.randint(1, 30))
        if cancelled_at <= DATA_END:
            return [plan, price, trial_start, trial_end, "cancelled", trial_end, cancelled_at]

    return [plan, price, trial_start, trial_end, "active", trial_end, None]


# ---------------- GENERATE AND SAVE ----------------
session_id = 0
event_id = 0
subscription_id = 0

with (
    open("users.csv", "w", newline="") as users_file,
    open("onboarding_steps.csv", "w", newline="") as steps_file,
    open("sessions.csv", "w", newline="") as sessions_file,
    open("events.csv", "w", newline="") as events_file,
    open("subscriptions.csv", "w", newline="") as subs_file,
):
    users_writer = csv.writer(users_file)
    steps_writer = csv.writer(steps_file)
    sessions_writer = csv.writer(sessions_file)
    events_writer = csv.writer(events_file)
    subs_writer = csv.writer(subs_file)

    users_writer.writerow(["user_id", "signup_at", "channel", "device", "country",
                           "age_group", "learning_goal", "notifications_enabled"])
    steps_writer.writerow(["user_id", "step_number", "step_name", "completed_at"])
    sessions_writer.writerow(["session_id", "user_id", "started_at", "ended_at",
                              "lessons_completed"])
    events_writer.writerow(["event_id", "session_id", "user_id", "event_name", "event_at"])
    subs_writer.writerow(["subscription_id", "user_id", "plan", "price_usd",
                          "trial_started_at", "trial_ended_at", "status",
                          "paid_started_at", "cancelled_at"])

    for user_id in range(1, NUM_USERS + 1):
        # who the user is
        signup_at = random_signup_time()
        channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS)[0]
        device = random.choices(DEVICES, weights=DEVICE_WEIGHTS)[0]
        country = random.choices(COUNTRIES, weights=COUNTRY_WEIGHTS)[0]
        age_group = random.choices(AGE_GROUPS, weights=AGE_WEIGHTS)[0]
        goal = random.choices(GOALS, weights=GOAL_WEIGHTS)[0]

        # onboarding funnel
        steps_done = simulate_onboarding(signup_at, channel, device)
        for step_number, (step_name, completed_at) in enumerate(steps_done, start=1):
            steps_writer.writerow([user_id, step_number, step_name, fmt(completed_at)])

        # notifications (asked at step 3, goal_selected)
        notifications = False
        if len(steps_done) >= 3 and random.random() < NOTIFICATION_CHANCE[device]:
            notifications = True

        users_writer.writerow([user_id, fmt(signup_at), channel, device, country,
                               age_group, goal, notifications])

        # daily activity
        sessions = simulate_activity(signup_at, steps_done, channel, notifications)
        for session in sessions:
            session_id = session_id + 1
            started_at = session[0][1]
            ended_at = session[-1][1] + timedelta(minutes=1)

            lessons = 0
            for event_name, event_time in session:
                if event_name == "lesson_completed":
                    lessons = lessons + 1

            sessions_writer.writerow([session_id, user_id, fmt(started_at),
                                      fmt(ended_at), lessons])

            for event_name, event_time in session:
                event_id = event_id + 1
                events_writer.writerow([event_id, session_id, user_id, event_name,
                                        fmt(event_time)])

        # trial and subscription
        subscription = simulate_subscription(signup_at, sessions)
        if subscription is not None:
            subscription_id = subscription_id + 1
            plan, price, trial_start, trial_end, status, paid_start, cancelled_at = subscription
            subs_writer.writerow([subscription_id, user_id, plan, price,
                                  fmt(trial_start), fmt(trial_end), status,
                                  fmt(paid_start), fmt(cancelled_at)])

print(f"Done! {NUM_USERS} users, {session_id} sessions, {event_id} events, {subscription_id} trials.")