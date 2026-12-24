# VolunteerHub – Student Volunteering & Community Service Hours System

> **Volunteer Today, Make an Impact Tomorrow.**

Software Engineering (901341) · Stage 4: Final Release (MVP, no defense)
Idea #16 · Team **VolunteerHub/5** · Section S2 · Prof. Omar Shatanwi · Al al-Bayt University · First Semester 2026–2027

## The idea

Students at Al al-Bayt University need volunteering hours, but opportunities, sign-ups and approved hours are usually tracked on paper and in chat groups. **VolunteerHub** puts them in one place:

- the **Admin** publishes volunteer opportunities and gets reports and transcripts,
- **Students** search opportunities, sign up, cancel, and submit the hours they completed,
- **Supervisors** approve or reject the submitted hours of the opportunities they supervise.

Only **approved** hours count in a student's total and transcript.

## Team

| Member | Student ID | Role | Main files in this repository |
| --- | --- | --- | --- |
| وعود محمود وزان الخزاعلة (Leader) | 2300908068 | Backend CRUD & Business Logic | `src/app.py`, `src/auth/`, `src/transactions/` |
| لين عمر سعيد الحنيطي | 2350902036 | System Architecture & Database Design | `database/`, `src/db.py`, `src/admin/` |
| دانية عبد الله كامل الشرقاوي | 2300902179 | Frontend UI & User Flows | `src/templates/`, `src/static/` |
| تسنيم نايل فرحان الدعجة | 2500908025 | Analysis & Use Case Modeling | `src/catalog/`, `README.md` |
| ديما وصفي خالد الشرعة | 2350908034 | Testing, QA & Documentation | `tests/`, `docs/TEST_CASES.md` |

## Tech stack

- **Python 3.10+** with **Flask** (web framework)
- **SQLite** (built into Python) – schema in `database/schema.sql`
- **pytest** for unit tests
- **Bootstrap 5** for the interface (desktop and mobile)

## Architecture (3-Tier, from Stage 2)

```
Presentation Tier   src/templates/*.html  (UI-1 … UI-6)
        │  HTTP requests / HTML pages (src/app.py routes)
Business Logic Tier src/auth/          Auth & Role Guard          (FR-1)
                    src/catalog/       Search & Filter Service    (FR-2)
                    src/transactions/  Registration Engine +
                                       Hours Workflow Engine      (FR-3, FR-4)
                    src/admin/         Admin & Report Service     (FR-5)
        │  SQL queries with parameters, atomic transactions
Data Tier           database/schema.sql  Users · Opportunities · Registrations · HoursRecords
```

## Repository structure

```
├── README.md
├── requirements.txt
├── database/
│   ├── schema.sql          4 tables, PK / FK / UNIQUE / CHECK constraints
│   └── seed.sql            sample accounts and opportunities
├── src/
│   ├── app.py              Flask routes (connects UI to the services)
│   ├── db.py               database connection + init_db()
│   ├── auth/auth_service.py
│   ├── catalog/search_service.py
│   ├── transactions/registration_service.py
│   ├── admin/admin_service.py
│   ├── templates/          HTML pages
│   └── static/
│       ├── style.css       brand colours (teal #0F766E / #115E59)
│       └── img/            official VolunteerHub logo
├── tests/                  pytest unit tests (51 tests, AC-1 … AC-10)
└── docs/TEST_CASES.md      documented test cases
```

## How to run

```bash
git clone <repository-url>
cd <repository-folder>
pip install -r requirements.txt
python -m src.db            # creates database/volunteerhub.db with sample data
python -m src.app           # open http://127.0.0.1:5000
```

To reset the data at any time, run `python -m src.db` again.

### Test accounts (password for all: `123456`)

| Role | University ID | Name |
| --- | --- | --- |
| Admin | `A0001` | Registrar Admin |
| Supervisor | `S1001` | Dr. Ahmad Saleh |
| Supervisor | `S1002` | Dr. Huda Nasser |
| Student | `2300900001` | Sara Ali |
| Student | `2300900002` | Noor Hasan |

## How to run the tests

```bash
python -m pytest -v
```

Expected result: **51 passed**. Each test builds a fresh temporary database from `schema.sql` + `seed.sql`, so tests never change the real data. The documented test cases are in [`docs/TEST_CASES.md`](docs/TEST_CASES.md).

## Quick User Guide

### 1. Roles

| Role | What they can do | Home page after sign in |
| --- | --- | --- |
| **Student** | Search opportunities, sign up, cancel before the date, submit hours after the date, see own transcript | Opportunities |
| **Supervisor** | Approve or reject submitted hours for the opportunities assigned to them | Hours Review |
| **Admin** | Add, edit and delete opportunities; see summary numbers; generate any student's approved-hours transcript | Dashboard |

### 2. Sign in (all roles)

1. Open `http://127.0.0.1:5000`.
2. Enter your **University ID** and **Password**, then press **Sign In**.
3. You land on the home page of your role. Use **Sign out** (top right) when you finish.

### 3. Student

**Search and filter**
1. On **Opportunities**, type a word from the title (e.g. `blood`), and/or choose a date, location or status.
2. Press **Search**. Each result shows the date, location, hours and seats left.

**Sign up (create)**
1. Press **View details** on an opportunity.
2. Press **Sign Up**. Your registration appears in **My Registrations** with status *Registered*.
3. If the opportunity is *Full* or *Closed*, the button shows **Sign-up closed** instead.

**Cancel or submit hours (update)**
1. Open **My Registrations**.
2. **Before** the activity date: press **Cancel** and confirm. Your seat is released.
3. **After** the activity date: enter the hours you did and press **Submit Hours**. The status becomes *Submitted* until the supervisor reviews it.
4. **My Transcript** lists your approved hours and their total.

### 4. Supervisor

1. Open **Hours Review**. It lists the submitted hours of **your** opportunities only.
2. Press **Approve** or **Reject** for each record.
3. Use the status menu (Submitted / Approved / Rejected) to see earlier decisions.

### 5. Admin (manage and reports)

1. **Dashboard** shows the number of opportunities, active registrations and approved hours.
2. **Add Opportunity**: fill in title, description, location, date, hours, capacity and supervisor, then **Save**.
3. **Edit** / **Delete** next to each opportunity (delete asks for confirmation and removes its registrations).
4. **Transcripts**: choose a student and press **Generate** to see approved hours only, with the total.

### 6. Messages you may see

| Situation | Message | Colour |
| --- | --- | --- |
| Sign up succeeded | You are registered for "…". Status: Registered. | ✔ green |
| Cancel succeeded | Registration cancelled. Your seat has been released. | ✔ green |
| Hours submitted / reviewed | 3.0 hours submitted for review. · Hours approved. | ✔ green |
| Opportunity added / updated / deleted | Opportunity "…" added. · … updated. · Opportunity deleted. | ✔ green |
| Wrong ID or password | Invalid university ID or password. Please try again. | ✖ red |
| Opening another role's page | Access denied: this page is for Admin users only. | ✖ red |
| Opening a page without signing in | Please sign in first. | ✖ red |
| Opportunity is full / past | Sign up is not possible: this opportunity is Full / Closed. | ✖ red |
| Signing up twice | You are already registered for this opportunity. | ✖ red |
| Cancelling on or after the date | Cancellation is only allowed before the activity date. | ✖ red |
| Submitting hours too early / twice / too many | Hours can be submitted only after the activity date. · Hours were already submitted for this registration. · Hours must be more than 0 and at most 3.0. | ✖ red |
| Reviewing another supervisor's record | You can only review hours for opportunities you supervise. | ✖ red |
| Reviewing the same record twice | Already approved - a record cannot be reviewed twice. | ✖ red |
| Missing or wrong opportunity data | Please fill in the title field. · Hours and capacity must be greater than 0. · The date of a new opportunity cannot be in the past. | ✖ red |

## Requirements traceability (FR → code → tests)

| Requirement | Code | UI | Tests | Acceptance criteria |
| --- | --- | --- | --- | --- |
| FR-1 Sign in & roles | `src/auth/auth_service.py` | UI-1 | `tests/test_auth.py` | AC-1, AC-2, AC-3 |
| FR-2 Browse & search | `src/catalog/search_service.py` | UI-2, UI-4 | `tests/test_catalog.py` | AC-4 |
| FR-3 Sign up | `src/transactions/registration_service.py` → `sign_up` | UI-3 | `tests/test_transactions.py` | AC-5, AC-6 |
| FR-4 Cancel / submit / approve hours | `registration_service.py` → `cancel`, `submit_hours`, `review_hours` | UI-4, UI-5 | `tests/test_transactions.py` | AC-7, AC-8 |
| FR-5 Manage & reports | `src/admin/admin_service.py` | UI-6 | `tests/test_admin.py` | AC-9, AC-10 |
| Final release checks | `close_past_opportunities`, date rule, Sign Up button | UI-2, UI-3, UI-6 | `tests/test_final_release.py` | NFR-1, NFR-4 |

| Non-functional requirement | How it is covered |
| --- | --- |
| NFR-1 Usability | Clear green (✔) and red (✖) messages after every action |
| NFR-2 Performance | One parameterised SQL query per search, indexes on date and student |
| NFR-3 Security | Passwords stored as hashes; `@require_role` blocks other roles |
| NFR-4 Reliability | UNIQUE constraints, atomic transactions, hours cannot be approved twice, past opportunities close automatically |
| NFR-5 Compatibility | Bootstrap responsive layout for desktop and phone screens |

## MVP scope

In scope: sign in with roles, browse/search, sign up with capacity and duplicate checks, cancel before the activity date, submit hours after it, supervisor approve/reject, admin add/edit/delete, reports and transcript.

Out of scope (as agreed in Stage 1): self-registration, email/SMS notifications, mobile app, payments, integration with the university system.

## Stage 4 — final release changes

| # | Change | File |
| --- | --- | --- |
| 1 | Opportunities whose date has passed are shown as **Closed** automatically | `src/catalog/search_service.py`, `src/app.py` |
| 2 | A new opportunity cannot be added with a date in the past | `src/admin/admin_service.py` |
| 3 | The **Sign Up** button is replaced by **Sign-up closed** when an opportunity is Full or Closed | `src/templates/opportunity.html` |
| 4 | 6 new unit tests for these rules (51 in total) and documented test cases | `tests/test_final_release.py`, `docs/TEST_CASES.md` |
| 5 | README updated with the idea and the Quick User Guide | `README.md` |
