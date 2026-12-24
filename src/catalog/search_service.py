"""FR-2 Browse & Search (Business Logic Tier - Search & Filter Service).

All queries use parameters (?) - never string concatenation of user input.
"""
from datetime import date as _date

# A seat is taken by registrations that are still active.
SEATS_LEFT_SQL = """
    o.capacity - (SELECT COUNT(*) FROM Registrations r
                  WHERE r.opportunity_id = o.opportunity_id
                    AND r.status IN ('Registered', 'Completed')) AS seats_left
"""


def close_past_opportunities(db, today=None):
    """Mark every opportunity whose date has passed as Closed; returns how many changed."""
    today = today or _date.today().isoformat()
    with db:
        cur = db.execute(
            "UPDATE Opportunities SET status = 'Closed' WHERE date < ? AND status != 'Closed'",
            (today,),
        )
    return cur.rowcount


def search_opportunities(db, q="", date=None, location=None, status=None):
    """Filter by title keyword, exact date, location keyword and status."""
    sql = f"SELECT o.*, {SEATS_LEFT_SQL} FROM Opportunities o WHERE 1 = 1"
    params = []
    if q and q.strip():
        sql += " AND o.title LIKE ?"
        params.append(f"%{q.strip()}%")
    if date:
        sql += " AND o.date = ?"
        params.append(date)
    if location and location.strip():
        sql += " AND o.location LIKE ?"
        params.append(f"%{location.strip()}%")
    if status:
        sql += " AND o.status = ?"
        params.append(status)
    sql += " ORDER BY o.date"
    return [dict(row) for row in db.execute(sql, params)]


def get_opportunity(db, opportunity_id):
    """One opportunity with its supervisor name and remaining seats, or None."""
    row = db.execute(
        f"""SELECT o.*, u.full_name AS supervisor_name, {SEATS_LEFT_SQL}
            FROM Opportunities o JOIN Users u ON u.user_id = o.supervisor_id
            WHERE o.opportunity_id = ?""",
        (opportunity_id,),
    ).fetchone()
    return dict(row) if row else None


def my_registrations(db, student_id):
    """Only this student's registrations (a student never sees other students)."""
    rows = db.execute(
        """SELECT r.registration_id, r.status, r.created_at,
                  o.opportunity_id, o.title, o.date, o.location, o.hours_value,
                  h.record_id, h.hours_claimed, h.status AS hours_status
           FROM Registrations r
           JOIN Opportunities o ON o.opportunity_id = r.opportunity_id
           LEFT JOIN HoursRecords h ON h.registration_id = r.registration_id
           WHERE r.student_id = ?
           ORDER BY o.date DESC""",
        (student_id,),
    )
    return [dict(row) for row in rows]


def approved_total(db, student_id):
    """Total of this student's APPROVED hours only."""
    row = db.execute(
        """SELECT COALESCE(SUM(h.hours_claimed), 0) AS total
           FROM HoursRecords h JOIN Registrations r ON r.registration_id = h.registration_id
           WHERE r.student_id = ? AND h.status = 'Approved'""",
        (student_id,),
    ).fetchone()
    return float(row["total"])
