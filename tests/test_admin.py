"""FR-5 Manage & Reports — AC-9, AC-10."""
from conftest import TODAY

from src.admin import admin_service
from src.catalog import search_service

NEW_OPPORTUNITY = {
    "title": "Beach Clean-up",
    "description": "Collect plastic on the beach.",
    "location": "Aqaba",
    "date": "2027-04-01",
    "hours_value": "3",
    "capacity": "25",
    "supervisor_id": "3",
}


def test_ac9_admin_adds_opportunity_and_it_appears_in_listing(db):
    ok, message = admin_service.add_opportunity(db, NEW_OPPORTUNITY, created_by=1, today=TODAY)
    assert ok, message
    titles = [o["title"] for o in search_service.search_opportunities(db, q="Beach")]
    assert titles == ["Beach Clean-up"]
    assert admin_service.summary(db)["opportunities"] == 6


def test_ac9_admin_edits_opportunity(db):
    data = dict(NEW_OPPORTUNITY, title="Tree Planting – Day 2", capacity="40", supervisor_id="2")
    ok, message = admin_service.update_opportunity(db, 1, data)
    assert ok, message
    assert search_service.get_opportunity(db, 1)["title"] == "Tree Planting – Day 2"


def test_ac9_admin_deletes_opportunity(db):
    ok, _ = admin_service.delete_opportunity(db, 2)
    assert ok
    assert search_service.get_opportunity(db, 2) is None


def test_invalid_opportunity_data_is_rejected(db):
    bad = dict(NEW_OPPORTUNITY, capacity="0")
    ok, _ = admin_service.add_opportunity(db, bad, created_by=1, today=TODAY)
    assert not ok
    not_a_supervisor = dict(NEW_OPPORTUNITY, supervisor_id="4")   # user 4 is a student
    ok, _ = admin_service.add_opportunity(db, not_a_supervisor, created_by=1, today=TODAY)
    assert not ok


def test_capacity_cannot_drop_below_registered_students(db):
    data = dict(NEW_OPPORTUNITY, capacity="1")                    # opportunity 3 has 2 students
    ok, _ = admin_service.update_opportunity(db, 3, data)
    assert not ok


def test_ac10_transcript_lists_only_approved_hours_with_correct_total(db):
    records, total = admin_service.transcript(db, 4)              # Sara
    assert [r["title"] for r in records] == ["Food Bank Packing"]
    assert total == 2.5
    records, total = admin_service.transcript(db, 5)              # Noor: submitted, not approved
    assert records == [] and total == 0


def test_summary_counts(db):
    stats = admin_service.summary(db)
    assert stats == {"opportunities": 5, "registrations": 6, "approved_hours": 2.5}


def test_admin_dashboard_page_loads(client):
    from conftest import sign_in
    sign_in(client, "A0001")
    response = client.get("/admin")
    assert response.status_code == 200
    assert b"Manage Opportunities" in response.data
