"""FR-5 Manage & Reports (Admin & Report Service + Integrity Guard).

Admin adds, edits and deletes opportunities, sees summary numbers,
and generates an approved-hours transcript for one student.
"""
from datetime import date as _date

REQUIRED_FIELDS = ("title", "location", "date", "hours_value", "capacity", "supervisor_id")


def _validate(db, data):
    """Return (clean_data, None) or (None, error_message)."""
    for field in REQUIRED_FIELDS:
        if str(data.get(field, "")).strip() == "":
            return None, f"Please fill in the {field.replace('_', ' ')} field."
    try:
        _date.fromisoformat(str(data["date"]))
    except ValueError:
        return None, "Date must be in the format YYYY-MM-DD."
    try:
        hours_value = float(data["hours_value"])
        capacity = int(data["capacity"])
        supervisor_id = int(data["supervisor_id"])
    except (TypeError, ValueError):
        return None, "Hours, capacity and supervisor must be numbers."
    if hours_value <= 0 or capacity <= 0:
        return None, "Hours and capacity must be greater than 0."
    sup = db.execute("SELECT role FROM Users WHERE user_id = ?", (supervisor_id,)).fetchone()
    if sup is None or sup["role"] != "Supervisor":
        return None, "Please choose a valid supervisor."
    return {
        "title": data["title"].strip(),
        "description": (data.get("description") or "").strip(),
        "location": data["location"].strip(),
        "date": str(data["date"]),
        "hours_value": hours_value,
        "capacity": capacity,
        "supervisor_id": supervisor_id,
    }, None


def _active_count(db, opportunity_id):
    return db.execute(
        "SELECT COUNT(*) FROM Registrations WHERE opportunity_id = ? "
        "AND status IN ('Registered', 'Completed')",
        (opportunity_id,),
    ).fetchone()[0]


def add_opportunity(db, data, created_by, today=None):
    clean, error = _validate(db, data)
    if error:
        return False, error
    today = today or _date.today().isoformat()
    if clean["date"] < today:  # a new opportunity cannot start in the past
        return False, "The date of a new opportunity cannot be in the past."
    with db:
        db.execute(
            """INSERT INTO Opportunities (title, description, location, date, hours_value,
                                          capacity, supervisor_id, created_by, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Open')""",
            (clean["title"], clean["description"], clean["location"], clean["date"],
             clean["hours_value"], clean["capacity"], clean["supervisor_id"], created_by),
        )
    return True, f'Opportunity "{clean["title"]}" added.'


def update_opportunity(db, opportunity_id, data):
    current = db.execute("SELECT * FROM Opportunities WHERE opportunity_id = ?",
                         (opportunity_id,)).fetchone()
    if current is None:
        return False, "Opportunity not found."
    clean, error = _validate(db, data)
    if error:
        return False, error
    taken = _active_count(db, opportunity_id)
    if clean["capacity"] < taken:
        return False, f"Capacity cannot be less than the {taken} students already registered."
    if current["status"] == "Closed":
        status = "Closed"
    else:
        status = "Full" if taken >= clean["capacity"] else "Open"
    with db:
        db.execute(
            """UPDATE Opportunities SET title = ?, description = ?, location = ?, date = ?,
                      hours_value = ?, capacity = ?, supervisor_id = ?, status = ?
               WHERE opportunity_id = ?""",
            (clean["title"], clean["description"], clean["location"], clean["date"],
             clean["hours_value"], clean["capacity"], clean["supervisor_id"], status,
             opportunity_id),
        )
    return True, f'Opportunity "{clean["title"]}" updated.'


def delete_opportunity(db, opportunity_id):
    with db:
        cur = db.execute("DELETE FROM Opportunities WHERE opportunity_id = ?", (opportunity_id,))
    if cur.rowcount == 0:
        return False, "Opportunity not found."
    return True, "Opportunity deleted."


def list_opportunities(db):
    rows = db.execute(
        """SELECT o.*, (SELECT COUNT(*) FROM Registrations r
                        WHERE r.opportunity_id = o.opportunity_id
                          AND r.status IN ('Registered', 'Completed')) AS taken
           FROM Opportunities o ORDER BY o.date DESC"""
    )
    return [dict(row) for row in rows]


def list_users(db, role):
    rows = db.execute("SELECT user_id, full_name, university_id FROM Users WHERE role = ? "
                      "ORDER BY full_name", (role,))
    return [dict(row) for row in rows]


def summary(db):
    """Numbers for the dashboard cards (approved hours only)."""
    return {
        "opportunities": db.execute("SELECT COUNT(*) FROM Opportunities").fetchone()[0],
        "registrations": db.execute(
            "SELECT COUNT(*) FROM Registrations WHERE status != 'Cancelled'").fetchone()[0],
        "approved_hours": float(db.execute(
            "SELECT COALESCE(SUM(hours_claimed), 0) FROM HoursRecords WHERE status = 'Approved'"
        ).fetchone()[0]),
    }


def transcript(db, student_id):
    """(records, total) - APPROVED hours only, with the correct total (AC-10)."""
    rows = db.execute(
        """SELECT o.title, o.date, o.location, h.hours_claimed, h.reviewed_at
           FROM HoursRecords h
           JOIN Registrations r ON r.registration_id = h.registration_id
           JOIN Opportunities o ON o.opportunity_id = r.opportunity_id
           WHERE r.student_id = ? AND h.status = 'Approved'
           ORDER BY o.date""",
        (student_id,),
    )
    records = [dict(row) for row in rows]
    total = sum(rec["hours_claimed"] for rec in records)
    return records, total
