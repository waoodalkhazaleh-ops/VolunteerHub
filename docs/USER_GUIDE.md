# VolunteerHub - User Guide

## Stage 4: Final Release

**Project:** Student Volunteering & Community Service Hours System
**Team:** VolunteerHub / 5
**Prepared by:** Dima Wasfi Khaled Alshraah
**Student ID:** 2350908034
**Role:** Testing, QA & Documentation

## 1. Introduction

VolunteerHub is a web-based system that allows university
students to discover volunteer opportunities, register for
activities, submit completed volunteer hours, and view
their approved community service hours.

The system supports three user roles:
- Student
- Supervisor
- Administrator

## 2. Running the System

1. Clone the VolunteerHub GitHub repository.
2. Install the required Python packages.
3. Initialize the sample database.
4. Start the Flask application.

Run the following commands:

    git clone https://github.com/waoodalkhazaleh-ops/VolunteerHub.git
    cd VolunteerHub
    pip install -r requirements.txt
    python -m src.db
    python -m src.app

Open http://127.0.0.1:5000 in your browser.

## 3. Demo Accounts

| Role | University ID | Demo Password |
| --- | --- | --- |
| Student | 2300900001 | 123456 |
| Student | 2300900002 | 123456 |
| Supervisor | S1001 | 123456 |
| Supervisor | S1002 | 123456 |
| Administrator | A0001 | 123456 |

These accounts are intended for demonstration and testing only.

## 4. Signing In (FR-1)

1. Open the Sign In page.
2. Enter your university ID and password.
3. Click Sign In.
4. The system redirects you to the appropriate dashboard
   according to your assigned role.

Invalid credentials display an error message.
Users cannot access pages assigned to other roles.

## 5. Student Guide

### 5.1 Browse and Search Opportunities (FR-2)

1. Sign in using a student account.
2. Open the Opportunities page.
3. Enter a keyword or select a date, location, or status.
4. Click Search.
5. Select View Details to see opportunity information.

### 5.2 Register for an Opportunity (FR-3)

1. Select an opportunity with Open status.
2. Click View Details.
3. Click Sign Up.
4. A confirmation message appears.
5. The registration status becomes Registered.

Full, closed, and duplicate registrations are rejected.

### 5.3 Cancel a Registration (FR-4)

1. Open My Registrations.
2. Select the registered opportunity.
3. Click Cancel.

Cancellation is allowed only before the activity date.
The released seat becomes available again.

### 5.4 Submit Volunteer Hours (FR-4)

1. Open My Registrations.
2. Select a completed activity.
3. Enter the completed volunteer hours.
4. Click Submit Hours.

The hours are submitted for supervisor review.

Hours cannot be submitted before the activity date,
more than once, or above the opportunity's hours value.

### 5.5 View Approved Hours

1. Open My Transcript.
2. Review approved volunteer hours.
3. Check the total approved community service hours.

Only approved hours are included in the total.

## 6. Supervisor Guide (FR-4)

1. Sign in using a supervisor account.
2. Open Hours Review.
3. View submitted hours for assigned opportunities.
4. Review the student's submitted hours.
5. Click Approve or Reject.

Supervisors cannot review records belonging to another
supervisor or review the same record twice.

## 7. Administrator Guide (FR-5)

### 7.1 View Dashboard

Sign in using an administrator account to view
opportunities, registrations, and approved hours.

### 7.2 Create an Opportunity

1. Click Add Opportunity.
2. Enter the title, description, location, and date.
3. Enter the hours value and capacity.
4. Select the assigned supervisor.
5. Click Save.

The new opportunity appears in the listing.

### 7.3 Edit an Opportunity

1. Locate the opportunity in the dashboard.
2. Click Edit.
3. Update the required information.
4. Save the changes.

Capacity cannot be reduced below the number of
registered students.

### 7.4 Delete an Opportunity

1. Locate the opportunity.
2. Click Delete.

The deleted opportunity is removed from the listing.

### 7.5 Generate Reports

1. Open Transcripts.
2. Select a student.
3. Click Generate.
4. Review the approved hours and total.

## 8. Confirmation and Error Messages

| Action | Expected Feedback |
| --- | --- |
| Valid login | Appropriate role dashboard opens |
| Invalid login | Invalid university ID or password |
| Successful registration | Registration confirmed |
| Duplicate registration | Already registered |
| Full opportunity | Registration rejected |
| Closed opportunity | Registration rejected |
| Successful cancellation | Registration cancelled |
| Submit hours | Hours submitted for review |
| Approve hours | Hours approved |
| Unauthorized access | Access denied |
| Add opportunity | Opportunity added |
| Invalid opportunity data | Validation error |

## 9. Quality and Usability

The system is designed to support the following
non-functional requirements:

- NFR-1: Usability through consistent navigation
  and clear feedback messages.
- NFR-2: Performance through database queries
  and indexed fields.
- NFR-3: Security through password hashing
  and role-based access control.
- NFR-4: Reliability through validation,
  database constraints, and transaction rules.
- NFR-5: Compatibility through responsive
  Bootstrap layouts.

## 10. Troubleshooting

- If login fails, verify the university ID and password.
- If registration fails, check the opportunity status.
- If cancellation fails, check the activity date.
- If hours submission fails, check the date and hours value.
- If access is denied, verify your assigned user role.
- If the application does not start, verify that the
  dependencies are installed and the database is initialized.

## 11. Testing Documentation

Automated tests are available in the tests directory.

Run the tests using:

    python -m pytest -v

Detailed test cases are available in:

    docs/TEST_CASES.md

The Stage 3 report documented 45 successful unit tests
and 30 test cases. Final release results must be verified
against the latest version of the system.

## 12. Project Scope

VolunteerHub follows the approved three-tier architecture
and uses four database tables:

- Users
- Opportunities
- Registrations
- HoursRecords

The final release remains within the approved MVP scope.

---

VolunteerHub | Software Engineering | Stage 4
Testing, Quality Assurance & Documentation
