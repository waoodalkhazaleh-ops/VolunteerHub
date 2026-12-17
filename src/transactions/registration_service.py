"""FR-3 Sign up and FR-4 Update (Registration Engine + Hours Workflow Engine).

Every function that changes data returns (ok, message).
`today` can be passed as 'YYYY-MM-DD' so tests can check before/after the activity date.
Writes run inside `with db:` = one atomic transaction (commit, or rollback on error).
"""
import sqlite3
from datetime import date as _date

ACTIVE_STATUSES = ("Registered", "Completed")


def _today(today):
    return today or _date.today().isoformat()


def _active_count(db, opportunity_id):
    return db.execute(
        "SELECT COUNT(*) FROM Registrations WHERE opportunity_id = ? AND status IN (?, ?)",
        (opportunity_id, *ACTIVE_STATUSES),
    ).fetchone()[0]


# ---------------------------------------------------------------- FR-3 Sign up
def sign_up(db, student_id, opportunity_id, today=None):
    today = _today(today)
    opp = db.execute(
        "SELECT * FROM Opportunities WHERE opportunity_id = ?", (opportunity_id,)
    ).fetchone()
    if opp is None:
        return False, "Opportunity not found."
    if opp["status"] == "Closed" or opp["date"] < today:
        return False, "Sign up is not possible: this opportunity is Closed."
    if opp["status"] == "Full":
        return False, "Sign up is not possible: this opportunity is Full."

    existing = db.execute(
        "SELECT * FROM Registrations WHERE student_id = ? AND opportunity_id = ?",
        (student_id, opportunity_id),
    ).fetchone()
    if existing and existing["status"] != "Cancelled":
        return False, "You are already registered for this opportunity."

    with db:  # atomic: registration + seat count + status update
        taken = _active_count(db, opportunity_id)
        if taken >= opp["capacity"]:
            db.execute("UPDATE Opportunities SET status = 'Full' WHERE opportunity_id = ?",
                       (opportunity_id,))
            return False, "Sign up is not possible: this opportunity is Full."
        if existing:  # re-joining after a cancellation
            db.execute(
                "UPDATE Registrations SET status = 'Registered', created_at = CURRENT_TIMESTAMP "
                "WHERE registration_id = ?",
                (existing["registration_id"],),
            )
        else:
            db.execute(
                "INSERT INTO Registrations (student_id, opportunity_id, status) "
                "VALUES (?, ?, 'Registered')",
                (student_id, opportunity_id),
            )
        if taken + 1 >= opp["capacity"]:
            db.execute("UPDATE Opportunities SET status = 'Full' WHERE opportunity_id = ?",
                       (opportunity_id,))
    return True, f'You are registered for "{opp["title"]}". Status: Registered.'


def _student_registration(db, registration_id, student_id):
    return db.execute(
        """SELECT r.*, o.date, o.status AS opp_status, o.hours_value, o.title
           FROM Registrations r JOIN Opportunities o ON o.opportunity_id = r.opportunity_id
           WHERE r.registration_id = ? AND r.student_id = ?""",
        (registration_id, student_id),
    ).fetchone()


# ---------------------------------------------------------------- FR-4 Cancel
def cancel(db, registration_id, student_id, today=None):
    today = _today(today)
    reg = _student_registration(db, registration_id, student_id)
    if reg is None:
        return False, "Registration not found."
    if reg["status"] != "Registered":
        return False, "Only active registrations can be cancelled."
    if reg["date"] <= today:
        return False, "Cancellation is only allowed before the activity date."
    with db:
        db.execute("UPDATE Registrations SET status = 'Cancelled' WHERE registration_id = ?",
                   (registration_id,))
        if reg["opp_status"] == "Full":  # release the seat
            db.execute("UPDATE Opportunities SET status = 'Open' WHERE opportunity_id = ?",
                       (reg["opportunity_id"],))
    return True, "Registration cancelled. Your seat has been released."


# ---------------------------------------------------------------- FR-4 Submit hours
def submit_hours(db, registration_id, student_id, hours, today=None):
    today = _today(today)
    reg = _student_registration(db, registration_id, student_id)
    if reg is None:
        return False, "Registration not found."
    try:
        hours = float(hours)
    except (TypeError, ValueError):
        return False, "Please enter the number of hours."
    if hours <= 0 or hours > reg["hours_value"]:
        return False, f"Hours must be more than 0 and at most {reg['hours_value']}."
    if reg["status"] != "Registered":
        return False, "Hours were already submitted for this registration."
    if reg["date"] > today:
        return False, "Hours can be submitted only after the activity date."
    try:
        with db:
            db.execute("UPDATE Registrations SET status = 'Completed' WHERE registration_id = ?",
                       (registration_id,))
            db.execute(
                "INSERT INTO HoursRecords (registration_id, hours_claimed, status) "
                "VALUES (?, ?, 'Submitted')",
                (registration_id, hours),
            )
    except sqlite3.IntegrityError:  # UNIQUE(registration_id) - only one record
        return False, "Hours were already submitted for this registration."
    return True, f"{hours} hours submitted for review."


# ---------------------------------------------------------------- FR-4 Supervisor review
def pending_for_supervisor(db, supervisor_id, status="Submitted"):
    """Hours records for the opportunities this supervisor is assigned to."""
    sql = """SELECT h.*, u.full_name AS student_name, o.title, o.date
             FROM HoursRecords h
             JOIN Registrations r ON r.registration_id = h.registration_id
             JOIN Opportunities o ON o.opportunity_id = r.opportunity_id
             JOIN Users u ON u.user_id = r.student_id
             WHERE o.supervisor_id = ?"""
    params = [supervisor_id]
    if status:
        sql += " AND h.status = ?"
        params.append(status)
    return [dict(row) for row in db.execute(sql + " ORDER BY o.date DESC", params)]


def review_hours(db, record_id, supervisor_id, decision):
    if decision not in ("Approved", "Rejected"):
        return False, "Invalid decision."
    rec = db.execute(
        """SELECT h.*, o.supervisor_id
           FROM HoursRecords h
           JOIN Registrations r ON r.registration_id = h.registration_id
           JOIN Opportunities o ON o.opportunity_id = r.opportunity_id
           WHERE h.record_id = ?""",
        (record_id,),
    ).fetchone()
    if rec is None:
        return False, "Hours record not found."
    if rec["supervisor_id"] != supervisor_id:
        return False, "You can only review hours for opportunities you supervise."
    if rec["status"] != "Submitted":
        return False, f"Already {rec['status'].lower()} - a record cannot be reviewed twice."
    with db:
        cur = db.execute(
            "UPDATE HoursRecords SET status = ?, reviewed_by = ?, reviewed_at = CURRENT_TIMESTAMP "
            "WHERE record_id = ? AND status = 'Submitted'",
            (decision, supervisor_id, record_id),
        )
    if cur.rowcount != 1:  # someone reviewed it at the same moment (NFR-4)
        return False, "This record was already reviewed."
    return True, f"Hours {decision.lower()}."
