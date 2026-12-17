"""FR-1 Authentication & Roles (Business Logic Tier - Auth & Role Guard).

NFR-3: passwords are checked against stored hashes, and every protected
page is wrapped with @require_role(...) so other roles are rejected.
"""
from functools import wraps

from flask import flash, redirect, session, url_for
from werkzeug.security import check_password_hash

# Where each role lands after a successful sign in (Stage 1 - Flow 1)
HOME_BY_ROLE = {
    "Student": "opportunities",
    "Supervisor": "supervisor_hours",
    "Admin": "admin_dashboard",
}


def login(db, university_id, password):
    """Return the user as a dict when the credentials are valid, else None."""
    if not university_id or not password:
        return None
    row = db.execute(
        "SELECT * FROM Users WHERE university_id = ?", (university_id.strip(),)
    ).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return None
    user = dict(row)
    user.pop("password_hash")          # never send the hash to the session
    return user


def home_endpoint(role):
    return HOME_BY_ROLE.get(role, "login")


def has_role(user_role, *allowed_roles):
    return user_role in allowed_roles


def require_role(*roles):
    """Decorator: only signed-in users with one of `roles` may open the page."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please sign in first.", "error")
                return redirect(url_for("login"))
            if not has_role(session.get("role"), *roles):
                flash(f"Access denied: this page is for {' / '.join(roles)} users only.", "error")
                return redirect(url_for(home_endpoint(session.get("role"))))
            return view(*args, **kwargs)
        return wrapped
    return decorator
