# LingoLoop: Onboarding Funnel, Activation & Retention Analysis

A product analytics project on a fictional language-learning app, **LingoLoop**.
I generated a realistic event dataset with Python, loaded it into PostgreSQL, analysed it with SQL and built an interactive dashboard in **Apache Superset**.

> **Data note:** the data is synthetic, made by `generate_users.py`, a simulation with behaviour rules I chose (for example, referral users finish onboarding more often). Building it myself meant I knew the "true" patterns and could check that my analysis found them.

---

## Business questions

1. Where do new users drop off during onboarding?
2. Which acquisition channels bring users who activate and retain best?
3. Do activated users retain better than non-activated users?
4. How does retention change from one signup cohort to the next?
5. Does enabling notifications improve retention?
6. What share of free trials convert to paid?

## Key definitions

| Term | Definition |
|---|---|
| Active user | Opened the app at least once that day |
| **Activated user** (aha moment) | Completed **3+ lessons within 7 days** of signup |
| Retained user (Dn) | Active on day *n* after signup (D1, D7, D30) |
| Churned user | No activity for 14+ days |
| North Star metric | Weekly active learners: users completing at least 1 lesson per week |

---

## Dashboard

![LingoLoop dashboard in Apache Superset](screenshots/dashboard.jpg)

**Sections:**
- **KPIs:** signups, first-lesson completion, activation rate, trial to paid conversion
- **1. Onboarding & activation:** onboarding funnel, activation rate by channel
- **2. Retention:** retention curves (activated vs not, notifications on vs off), weekly cohort heatmap
- **3. Monetisation & key insights:** trial conversion by activation, findings and recommendations
- **Filters:** Channel and Device

---

## Key findings

| # | Finding |
|---|---|
| 1 | **Onboarding:** only **37.4%** of 20,000 signups complete a first lesson. The **placement test** is the biggest leak: **38%** of users who reach it drop out, twice the drop-off of any other step. |
| 2 | **Activation:** **25.9%** of all users activate, but **69%** of users who complete a first lesson go on to activate. The problem is getting users *to* the first lesson. |
| 3 | **Retention:** activated users retain **12× better** at D30 (**33.4% vs 2.7%**); D1 is 67% vs 24%. |
| 4 | **Channels:** referral users activate at **44.0%**, paid social at **11.5%**. Paid social brings 25% of signups but few activated users. |
| 5 | **Cohorts:** retention is **flat** across the June to November cohorts (about 23% in week 1, about 15% in week 4). The product is stable, but not improving. |
| 6 | **Notifications:** users with notifications on retain **28.9% vs 18.5%** at D30 (+10.4 pts, 1.56×). |
| 7 | **Monetisation:** **44.3%** of finished trials convert to paid (509 monthly, 210 annual). **97%** of trials come from activated users. The non-activated conversion rate (21%) rests on only 48 trials, too few to be reliable. |

### Caveats
- Activation and retention are **correlated, not proven causal**: motivated users self-select into both, and activation in week 1 partly overlaps with D1 and D7 retention by definition. D30 is the fairer comparison.
- Notification opt-in is also self-selected, and varies by device (Android about 65%, iOS about 45%).

## Recommendations

1. **A/B test a shorter or skippable placement test.** It loses about 27% of all signups at one step.
2. **Drive users to 3 lessons in week 1** (streaks, reminders, a starter challenge), and A/B test it against D30 retention to check causality.
3. **Judge channels on cost per activated user**, not cost per signup. Grow referrals (for example, "invite a friend, get a free week") and review paid-social targeting.
4. **Test a better notification permission prompt**, especially on iOS.

---

## Tech stack

| Layer | Tool |
|---|---|
| Data generation | Python 3 (standard library only: `random`, `csv`, `datetime`) |
| Database | PostgreSQL 17 (Docker) |
| Analysis | SQL: CTEs, window functions (`LAG`, `FIRST_VALUE`), `LEFT JOIN`, `generate_series`, cohort logic |
| BI / dashboard | Apache Superset 6 (Docker) |

## Data model

| Table | Rows | Grain |
|---|---|---|
| `users` | 20,000 | One row per user (channel, device, country, age group, goal, notifications) |
| `onboarding_steps` | 68,698 | One row per completed onboarding step |
| `sessions` | 182,727 | One row per app visit |
| `events` | 401,337 | One row per action (`app_open`, `lesson_completed`) |
| `subscriptions` | 1,624 | One row per free trial (status, plan, price, dates) |

## Project structure

```
lingoloop/
├── generate_users.py          # simulates users, onboarding, activity and subscriptions → 5 CSVs
├── load.sql                   # creates the PostgreSQL tables and loads the CSVs
├── sql/
│   ├── 01_load_data.sql
│   ├── 02_onboarding_funnel.sql          # funnel with % of signups and step conversion (window functions)
│   ├── 03_user_activation.sql            # one row per user, 3+ lessons in 7 days flag
│   ├── 04_retention_by_activation.sql    # D1–D30 retention curve, activated vs not
│   ├── 05_cohort_retention_weekly.sql    # monthly cohorts × weeks since signup
│   ├── 06_retention_by_notifications.sql # D1–D30 retention, notifications on vs off
│   └── 07_trial_conversion.sql           # trial → paid conversion
├── dashboard_export/          # Superset dashboard export (importable)
├── screenshots/               # dashboard screenshot
└── README.md
```

## How to reproduce

1. Generate the data: `py generate_users.py` (with `random.seed(42)` it gives the same data every time)
2. Start Superset with Docker (`docker compose -f docker-compose-image-tag.yml up` from the Superset repo)
3. Create the database: `docker exec superset_db psql -U superset -c "CREATE DATABASE lingoloop;"`
4. Load the data: `docker cp . superset_db:/tmp/lingoloop` then `docker exec superset_db psql -U superset -d lingoloop -f /tmp/lingoloop/load.sql`
5. In Superset, connect to PostgreSQL (host `db`, database `lingoloop`), then import the dashboard from `dashboard_export/` (Dashboards → Import)
