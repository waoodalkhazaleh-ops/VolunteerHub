"""VolunteerHub - Flask application (connects the Presentation Tier to the Business Logic Tier).

Run:  python -m src.app      then open http://127.0.0.1:5000
"""
import os

from flask import Flask, flash, g, redirect, render_template, request, session, url_for

from src import db as database
from src.admin import admin_service
from src.auth import auth_service
from src.auth.auth_service import require_role
from src.catalog import search_service
from src.transactions import registration_service


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "volunteerhub-dev-key")
    app.config["DATABASE"] = db_path or database.DEFAULT_DB_PATH

    if not os.path.exists(app.config["DATABASE"]):
        database.init_db(app.config["DATABASE"]).close()

    def get_db():
        if "db" not in g:
            g.db = database.get_db(app.config["DATABASE"])
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    def report(result):
        ok, message = result
        flash(message, "success" if ok else "error")
        return ok

    # ------------------------------------------------------------ UI-1 Sign in (FR-1)
    @app.route("/")
    def index():
        if "user_id" in session:
            return redirect(url_for(auth_service.home_endpoint(session["role"])))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = auth_service.login(get_db(), request.form.get("university_id", ""),
                                      request.form.get("password", ""))
            if user is None:
                flash("Invalid university ID or password. Please try again.", "error")
                return render_template("login.html"), 401
            session.clear()
            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]
            return redirect(url_for(auth_service.home_endpoint(user["role"])))
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have signed out.", "success")
        return redirect(url_for("login"))

    # ------------------------------------------------------------ UI-2 / UI-3 (FR-2, FR-3)
    @app.route("/opportunities")
    @require_role("Student")
    def opportunities():
        filters = {k: request.args.get(k, "") for k in ("q", "date", "location", "status")}
        search_service.close_past_opportunities(get_db())  # past dates show as Closed
        results = search_service.search_opportunities(get_db(), **filters)
        return render_template("opportunities.html", opportunities=results, filters=filters)

    @app.route("/opportunities/<int:opportunity_id>")
    @require_role("Student")
    def opportunity(opportunity_id):
        search_service.close_past_opportunities(get_db())
        opp = search_service.get_opportunity(get_db(), opportunity_id)
        if opp is None:
            flash("Opportunity not found.", "error")
            return redirect(url_for("opportunities"))
        return render_template("opportunity.html", opp=opp)

    @app.route("/opportunities/<int:opportunity_id>/signup", methods=["POST"])
    @require_role("Student")
    def signup(opportunity_id):
        report(registration_service.sign_up(get_db(), session["user_id"], opportunity_id))
        return redirect(url_for("opportunity", opportunity_id=opportunity_id))

    # ------------------------------------------------------------ UI-4 My registrations (FR-4, FR-2)
    @app.route("/my-registrations")
    @require_role("Student")
    def my_registrations():
        conn = get_db()
        return render_template(
            "my_registrations.html",
            registrations=search_service.my_registrations(conn, session["user_id"]),
            total=search_service.approved_total(conn, session["user_id"]),
            today=registration_service._today(None),
        )

    @app.route("/registrations/<int:registration_id>/cancel", methods=["POST"])
    @require_role("Student")
    def cancel_registration(registration_id):
        report(registration_service.cancel(get_db(), registration_id, session["user_id"]))
        return redirect(url_for("my_registrations"))

    @app.route("/registrations/<int:registration_id>/submit-hours", methods=["POST"])
    @require_role("Student")
    def submit_hours(registration_id):
        report(registration_service.submit_hours(get_db(), registration_id, session["user_id"],
                                                 request.form.get("hours_claimed")))
        return redirect(url_for("my_registrations"))

    @app.route("/my-transcript")
    @require_role("Student")
    def my_transcript():
        records, total = admin_service.transcript(get_db(), session["user_id"])
        student = {"full_name": session["full_name"]}
        return render_template("transcript.html", records=records, total=total,
                               student=student, students=None)

    # ------------------------------------------------------------ UI-5 Hours review (FR-4)
    @app.route("/supervisor/hours")
    @require_role("Supervisor")
    def supervisor_hours():
        status = request.args.get("status", "Submitted")
        records = registration_service.pending_for_supervisor(get_db(), session["user_id"], status)
        return render_template("supervisor_hours.html", records=records, status=status)

    @app.route("/hours/<int:record_id>/review", methods=["POST"])
    @require_role("Supervisor")
    def review_hours(record_id):
        report(registration_service.review_hours(get_db(), record_id, session["user_id"],
                                                 request.form.get("decision")))
        return redirect(url_for("supervisor_hours"))

    # ------------------------------------------------------------ UI-6 Admin dashboard (FR-5)
    @app.route("/admin")
    @require_role("Admin")
    def admin_dashboard():
        conn = get_db()
        search_service.close_past_opportunities(conn)
        return render_template("admin_dashboard.html", stats=admin_service.summary(conn),
                               opportunities=admin_service.list_opportunities(conn))

    @app.route("/admin/opportunities/new", methods=["GET", "POST"])
    @require_role("Admin")
    def new_opportunity():
        conn = get_db()
        if request.method == "POST":
            if report(admin_service.add_opportunity(conn, request.form, session["user_id"])):
                return redirect(url_for("admin_dashboard"))
        return render_template("opportunity_form.html", opp=request.form or None,
                               supervisors=admin_service.list_users(conn, "Supervisor"))

    @app.route("/admin/opportunities/<int:opportunity_id>/edit", methods=["GET", "POST"])
    @require_role("Admin")
    def edit_opportunity(opportunity_id):
        conn = get_db()
        if request.method == "POST":
            if report(admin_service.update_opportunity(conn, opportunity_id, request.form)):
                return redirect(url_for("admin_dashboard"))
            opp = dict(request.form.to_dict(), opportunity_id=opportunity_id)
        else:
            opp = search_service.get_opportunity(conn, opportunity_id)
            if opp is None:
                flash("Opportunity not found.", "error")
                return redirect(url_for("admin_dashboard"))
        return render_template("opportunity_form.html", opp=opp,
                               supervisors=admin_service.list_users(conn, "Supervisor"))

    @app.route("/admin/opportunities/<int:opportunity_id>/delete", methods=["POST"])
    @require_role("Admin")
    def delete_opportunity(opportunity_id):
        report(admin_service.delete_opportunity(get_db(), opportunity_id))
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/transcript")
    @require_role("Admin")
    def admin_transcript():
        conn = get_db()
        students = admin_service.list_users(conn, "Student")
        student_id = request.args.get("student_id", type=int)
        student, records, total = None, [], 0
        if student_id:
            student = next((s for s in students if s["user_id"] == student_id), None)
            if student:
                records, total = admin_service.transcript(conn, student_id)
        return render_template("transcript.html", students=students, student=student,
                               records=records, total=total, student_id=student_id)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
