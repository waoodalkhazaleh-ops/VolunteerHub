# VolunteerHub – Stage 3 Test Cases

Prepared by **Dima Al-Sharaa** (Testing, QA & Documentation) · Team VolunteerHub/5

All test cases are automated with **pytest** in the `tests/` folder and run on a fresh database built from `database/schema.sql` and `database/seed.sql`.

Run them with:

```bash
python -m pytest -v
```

**Result:** 51 tests passed, 0 failed.

## CRUD coverage

| Table | Create | Read | Update | Delete |
| --- | --- | --- | --- | --- |
| Opportunities | add_opportunity | search_opportunities, get_opportunity, list_opportunities | update_opportunity (status recalculated) | delete_opportunity |
| Registrations | sign_up | my_registrations | cancel, submit_hours (status) | cascade with the opportunity |
| HoursRecords | submit_hours | pending_for_supervisor, transcript, approved_total | review_hours (Approved / Rejected) | cascade with the registration |
| Users | pre-loaded (MVP scope) | login, list_users | — | — |

## Test cases

| ID | Covers | Scenario | Input / steps | Expected result | Unit test(s) | Status |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01 | AC-1 | Sign in with valid student account | ID 2300900001, password 123456 | Redirected to Opportunities page | `test_ac1_login_with_correct_credentials_returns_user` | ✅ Pass |
| TC-02 | AC-1 | Each role lands on its own dashboard | S1001 / A0001 with password 123456 | Supervisor → Hours Review; Admin → Dashboard | `test_ac1_each_role_lands_on_its_own_dashboard` | ✅ Pass |
| TC-03 | AC-2 | Sign in with wrong password | ID 2300900001, password wrong-password | Error message, HTTP 401, no session | `test_ac2_login_with_wrong_password_is_denied` | ✅ Pass |
| TC-04 | AC-2 | Unknown or empty university ID | ID 9999999999 / empty fields | Login refused | `test_ac2_unknown_or_empty_id_is_denied` | ✅ Pass |
| TC-05 | AC-3 | Student opens an Admin page | Signed in as student, open /admin | “Access denied”, admin page not shown | `test_ac3_student_cannot_open_admin_page` | ✅ Pass |
| TC-06 | AC-3 | Guest opens a protected page | No session, open /my-registrations | Redirected to Sign In | `test_ac3_guest_is_sent_to_login` | ✅ Pass |
| TC-07 | NFR-3 | Passwords are not stored as plain text | Read Users.password_hash | Value is a pbkdf2 hash, not 123456 | `test_passwords_are_stored_as_hashes` | ✅ Pass |
| TC-08 | AC-4 | Search by title keyword | q = “blood” | Only “Blood Donation Campaign” listed | `test_ac4_search_by_keyword_lists_only_matching` | ✅ Pass |
| TC-09 | AC-4 | Filter by status and location | status = Open; location = “library” | 2 Open results; 1 library result | `test_ac4_filter_by_status_and_location` | ✅ Pass |
| TC-10 | AC-4 | Filter by date | date = 2027-03-10 | Only “Campus Tree Planting Day” | `test_ac4_filter_by_date` | ✅ Pass |
| TC-11 | NFR-2 | Search input with SQL characters | q = ' OR 1=1 -- | Empty list, no error (parameterised query) | `test_search_input_is_not_injected` | ✅ Pass |
| TC-12 | FR-2 | Student sees only own registrations | student 4 vs student 5 | Each list contains only that student’s rows | `test_student_sees_only_own_registrations` | ✅ Pass |
| TC-13 | AC-5 | Sign up for an Open opportunity | Student 5 → opportunity 1 | Registration created with status Registered | `test_ac5_sign_up_for_open_opportunity` | ✅ Pass |
| TC-14 | AC-6 | Sign up for a Full opportunity | Student 4 → opportunity 3 (2/2) | Rejected: “this opportunity is Full” | `test_ac6_full_opportunity_is_rejected` | ✅ Pass |
| TC-15 | AC-6 | Sign up for a Closed / past opportunity | Student 6 → opportunity 5 | Rejected: “this opportunity is Closed” | `test_ac6_closed_opportunity_is_rejected` | ✅ Pass |
| TC-16 | AC-6 | Duplicate sign-up | Student 4 → opportunity 1 again | Rejected: “already registered” | `test_ac6_duplicate_sign_up_is_rejected` | ✅ Pass |
| TC-17 | FR-3 | Last seat turns the opportunity Full | Capacity 2, second sign-up | Opportunity status becomes Full | `test_last_seat_turns_opportunity_full` | ✅ Pass |
| TC-18 | FR-4 | Cancel before the activity date | Registration 5, today 2027-01-01 | Status Cancelled; opportunity back to Open | `test_cancel_before_activity_releases_seat` | ✅ Pass |
| TC-19 | FR-4 | Cancel after the activity date | Registration 2 (past activity) | Rejected: only before the activity date | `test_cancel_after_activity_date_is_rejected` | ✅ Pass |
| TC-20 | NFR-3 | Cancel another student’s registration | Student 5 cancels registration 1 | Rejected: registration not found | `test_student_cannot_cancel_someone_elses_registration` | ✅ Pass |
| TC-21 | FR-4 | Submit hours after the activity | Registration 2, 3.0 hours | Registration Completed; HoursRecord Submitted | `test_submit_hours_after_activity` | ✅ Pass |
| TC-22 | FR-4 | Submit hours before / twice / above value | Before date; repeat; 10 h on a 3 h activity | Each attempt rejected | `test_submit_hours_before_activity_is_rejected`, `test_submit_hours_twice_is_rejected`, `test_submit_more_hours_than_opportunity_value_is_rejected` | ✅ Pass |
| TC-23 | AC-7 | Supervisor approves hours | Record 1 by its supervisor (user 2) | Status Approved; student transcript total 3.0 | `test_ac7_supervisor_approves_hours_and_they_reach_transcript` | ✅ Pass |
| TC-24 | AC-8 | Another supervisor reviews the hours | Record 1 by user 3 | Rejected; status stays Submitted | `test_ac8_supervisor_cannot_review_another_supervisors_hours` | ✅ Pass |
| TC-25 | NFR-4 | Review the same record twice / invalid decision | Approve twice; decision “Maybe” | Second review and invalid decision rejected | `test_hours_cannot_be_approved_twice`, `test_invalid_decision_is_rejected`, `test_reject_hours` | ✅ Pass |
| TC-26 | AC-9 | Admin adds an opportunity | Beach Clean-up, 2027-04-01, 3 h, capacity 25 | Appears in search; total opportunities 6 | `test_ac9_admin_adds_opportunity_and_it_appears_in_listing` | ✅ Pass |
| TC-27 | AC-9 | Admin edits an opportunity | Opportunity 1: new title, capacity 40 | Details show the new title | `test_ac9_admin_edits_opportunity` | ✅ Pass |
| TC-28 | AC-9 | Admin deletes an opportunity | Opportunity 2 | Opportunity no longer found | `test_ac9_admin_deletes_opportunity` | ✅ Pass |
| TC-29 | FR-5 | Invalid opportunity data | Capacity 0; supervisor = a student; capacity below registered | Each save rejected with a message | `test_invalid_opportunity_data_is_rejected`, `test_capacity_cannot_drop_below_registered_students` | ✅ Pass |
| TC-30 | AC-10 | Approved-hours transcript | Student 4 (Sara) and student 5 (Noor) | Sara: 1 record, total 2.5 · Noor: none, total 0 | `test_ac10_transcript_lists_only_approved_hours_with_correct_total` | ✅ Pass |
| TC-31 | NFR-4 | Past opportunity closes automatically | Opportunity 1 date 2026-12-01, today 2027-01-01 | Status becomes Closed; running again changes nothing | `test_past_opportunity_is_closed_automatically` | ✅ Pass |
| TC-32 | NFR-4 | Future opportunities stay open | Close past opportunities, today 2027-01-01 | Opportunity 2 (2027-03-15) is still Open | `test_future_opportunities_stay_open` | ✅ Pass |
| TC-33 | FR-3 | Sign up after automatic closing | Opportunity 2 moved to the past, then sign-up | Rejected: “this opportunity is Closed” | `test_auto_closed_opportunity_rejects_sign_up` | ✅ Pass |
| TC-34 | FR-5 | Add an opportunity dated in the past | Date 2026-06-01, today 2027-01-01 | Rejected: date cannot be in the past | `test_new_opportunity_in_the_past_is_rejected` | ✅ Pass |
| TC-35 | NFR-1 | Sign Up button only when Open | Open opportunity 1 and Full opportunity 3 | Button on 1; “Sign-up closed” on 3 | `test_sign_up_button_only_for_open_opportunities` | ✅ Pass |
| TC-36 | NFR-1 | Listing shows past opportunity as Closed | Opportunity 2 dated 2020-01-01, search “blood” | Result shows the Closed badge | `test_listing_shows_past_opportunity_as_closed` | ✅ Pass |

## Test files

| File | Tests | Covers |
| --- | --- | --- |
| `tests/test_auth.py` | 7 | FR-1, AC-1 – AC-3, NFR-3 |
| `tests/test_catalog.py` | 8 | FR-2, AC-4, NFR-2 |
| `tests/test_transactions.py` | 18 | FR-3, FR-4, AC-5 – AC-8, NFR-4 |
| `tests/test_admin.py` | 8 | FR-5, AC-9, AC-10 |
| `tests/test_branding.py` | 4 | NFR-1 (logo and navigation) |
| `tests/test_final_release.py` | 6 | Stage 4 date rules and Sign Up button (NFR-1, NFR-4) |
| **Total** | **51** | |
