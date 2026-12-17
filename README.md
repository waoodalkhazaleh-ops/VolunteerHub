# VolunteerHub – Student Volunteering & Community Service Hours System

> **Volunteer Today, Make an Impact Tomorrow.**

Software Engineering (901341) · Stage 3: Implementation & Testing (MVP)
Idea #16 · Team **VolunteerHub/5** · Section S2 · Prof. Omar Shatanwi · Al al-Bayt University · First Semester 2026–2027

VolunteerHub is a web platform where Admins publish volunteer opportunities, Students sign up and submit their completed hours, and Supervisors approve or reject those hours. The Admin can see reports and generate an approved-hours transcript for any student.

## Team

| Member | Student ID | Role | Main files in this repository |
| --- | --- | --- | --- |
| وعود محمود وزان الخزاعلة (Leader) | 2300908068 | Backend CRUD & Business Logic | `src/app.py`, `src/auth/`, `src/transactions/` |
| لين عمر سعيد الحنيطي | 2350902036 | System Architecture & Database Design | `database/`, `src/db.py`, `src/admin/` |
| دانية عبد الله كامل الشرقاوي | 2300902179 | Frontend UI & User Flows | `src/templates/`, `src/static/` |
| تسنيم نايل فرحان الدعجة | 2500908025 | Analysis & Use Case Modeling | `src/catalog/`, `README.md` |
| ديما وصفي خالد الشرعة | 2350908034 | Testing, QA & Documentation | `tests/` |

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
└── tests/                  pytest unit tests (AC-1 … AC-10)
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

Each test builds a fresh temporary database from `schema.sql` + `seed.sql`, so tests never change the real data.

## Requirements traceability (FR → code → tests)

| Requirement | Code | UI | Tests | Acceptance criteria |
| --- | --- | --- | --- | --- |
| FR-1 Sign in & roles | `src/auth/auth_service.py` | UI-1 | `tests/test_auth.py` | AC-1, AC-2, AC-3 |
| FR-2 Browse & search | `src/catalog/search_service.py` | UI-2, UI-4 | `tests/test_catalog.py` | AC-4 |
| FR-3 Sign up | `src/transactions/registration_service.py` → `sign_up` | UI-3 | `tests/test_transactions.py` | AC-5, AC-6 |
| FR-4 Cancel / submit / approve hours | `registration_service.py` → `cancel`, `submit_hours`, `review_hours` | UI-4, UI-5 | `tests/test_transactions.py` | AC-7, AC-8 |
| FR-5 Manage & reports | `src/admin/admin_service.py` | UI-6 | `tests/test_admin.py` | AC-9, AC-10 |

| Non-functional requirement | How it is covered |
| --- | --- |
| NFR-1 Usability | Clear green (✔) and red (✖) messages after every action |
| NFR-2 Performance | One parameterised SQL query per search, indexes on date and student |
| NFR-3 Security | Passwords stored as hashes; `@require_role` blocks other roles |
| NFR-4 Reliability | UNIQUE constraints, atomic transactions, hours cannot be approved twice |
| NFR-5 Compatibility | Bootstrap responsive layout for desktop and phone screens |

## MVP scope

In scope: sign in with roles, browse/search, sign up with capacity and duplicate checks, cancel before the activity date, submit hours after it, supervisor approve/reject, admin add/edit/delete, reports and transcript.

Out of scope for this stage (as agreed in Stage 1): self-registration, email/SMS notifications, mobile app, payments, integration with the university system.
