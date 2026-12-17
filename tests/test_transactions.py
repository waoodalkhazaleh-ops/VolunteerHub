"""FR-3 Sign up and FR-4 Update — AC-5, AC-6, AC-7, AC-8 (NFR-4 Reliability)."""
from conftest import TODAY

from src.transactions import registration_service as reg


def status_of(db, table, key, value):
    return db.execute(f"SELECT status FROM {table} WHERE {key} = ?", (value,)).fetchone()[0]


# ---------------------------------------------------------------- FR-3
def test_ac5_sign_up_for_open_opportunity(db):
    ok, message = reg.sign_up(db, 5, 1, today=TODAY)          # Noor -> Tree Planting
    assert ok, message
    row = db.execute("SELECT status FROM Registrations WHERE student_id = 5 AND opportunity_id = 1").fetchone()
    assert row["status"] == "Registered"


def test_ac6_duplicate_sign_up_is_rejected(db):
    ok, message = reg.sign_up(db, 4, 1, today=TODAY)          # Sara is already registered
    assert not ok
    assert "already registered" in message


def test_ac6_full_opportunity_is_rejected(db):
    ok, message = reg.sign_up(db, 4, 3, today=TODAY)          # Book Sorting is Full
    assert not ok
    assert "Full" in message


def test_ac6_closed_opportunity_is_rejected(db):
    ok, message = reg.sign_up(db, 6, 5, today=TODAY)          # Food Bank is in the past
    assert not ok
    assert "Closed" in message


def test_last_seat_turns_opportunity_full(db):
    db.execute("UPDATE Opportunities SET capacity = 2 WHERE opportunity_id = 1")
    db.commit()
    ok, _ = reg.sign_up(db, 5, 1, today=TODAY)                # 2nd seat of 2
    assert ok
    assert status_of(db, "Opportunities", "opportunity_id", 1) == "Full"


# ---------------------------------------------------------------- FR-4 student updates
def test_cancel_before_activity_releases_seat(db):
    ok, _ = reg.cancel(db, 5, 6, today=TODAY)                 # Lina cancels Book Sorting (Full)
    assert ok
    assert status_of(db, "Registrations", "registration_id", 5) == "Cancelled"
    assert status_of(db, "Opportunities", "opportunity_id", 3) == "Open"


def test_cancel_after_activity_date_is_rejected(db):
    ok, message = reg.cancel(db, 2, 4, today=TODAY)           # Orphanage Visit already happened
    assert not ok
    assert "before the activity date" in message


def test_student_cannot_cancel_someone_elses_registration(db):
    ok, _ = reg.cancel(db, 1, 5, today=TODAY)                 # registration 1 belongs to Sara
    assert not ok


def test_submit_hours_after_activity(db):
    ok, message = reg.submit_hours(db, 2, 4, 3.0, today=TODAY)
    assert ok, message
    assert status_of(db, "Registrations", "registration_id", 2) == "Completed"
    assert status_of(db, "HoursRecords", "registration_id", 2) == "Submitted"


def test_submit_hours_before_activity_is_rejected(db):
    ok, message = reg.submit_hours(db, 1, 4, 2.0, today=TODAY)
    assert not ok
    assert "after the activity date" in message


def test_submit_hours_twice_is_rejected(db):
    reg.submit_hours(db, 2, 4, 3.0, today=TODAY)
    ok, _ = reg.submit_hours(db, 2, 4, 3.0, today=TODAY)
    assert not ok


def test_submit_more_hours_than_opportunity_value_is_rejected(db):
    ok, _ = reg.submit_hours(db, 2, 4, 10, today=TODAY)       # opportunity is worth 3 hours
    assert not ok


# ---------------------------------------------------------------- FR-4 supervisor review
def test_ac7_supervisor_approves_hours_and_they_reach_transcript(db):
    from src.admin import admin_service
    ok, _ = reg.review_hours(db, 1, 2, "Approved")            # Dr. Ahmad supervises opportunity 4
    assert ok
    assert status_of(db, "HoursRecords", "record_id", 1) == "Approved"
    records, total = admin_service.transcript(db, 5)
    assert total == 3.0 and records[0]["title"] == "Orphanage Visit"


def test_ac8_supervisor_cannot_review_another_supervisors_hours(db):
    ok, message = reg.review_hours(db, 1, 3, "Approved")      # Dr. Huda is NOT the supervisor
    assert not ok
    assert "only review hours" in message
    assert status_of(db, "HoursRecords", "record_id", 1) == "Submitted"


def test_hours_cannot_be_approved_twice(db):
    reg.review_hours(db, 1, 2, "Approved")
    ok, message = reg.review_hours(db, 1, 2, "Approved")
    assert not ok
    assert "cannot be reviewed twice" in message


def test_reject_hours(db):
    ok, _ = reg.review_hours(db, 1, 2, "Rejected")
    assert ok
    assert status_of(db, "HoursRecords", "record_id", 1) == "Rejected"


def test_invalid_decision_is_rejected(db):
    ok, _ = reg.review_hours(db, 1, 2, "Maybe")
    assert not ok


def test_sign_up_through_the_website(client):
    from conftest import sign_in
    sign_in(client, "2300900002")                             # Noor
    response = client.post("/opportunities/2/signup", follow_redirects=True)
    assert b"You are registered for" in response.data
