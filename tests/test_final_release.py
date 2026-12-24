"""Stage 4 final release checks — date rules and the Sign Up button (NFR-1, NFR-4)."""
from conftest import TODAY, sign_in

from src.admin import admin_service
from src.catalog import search_service
from src.db import get_db
from src.transactions import registration_service


def test_past_opportunity_is_closed_automatically(db):
    db.execute("UPDATE Opportunities SET date = '2026-12-01' WHERE opportunity_id = 1")
    db.commit()
    changed = search_service.close_past_opportunities(db, today=TODAY)
    assert changed == 1
    assert search_service.get_opportunity(db, 1)["status"] == "Closed"
    assert search_service.close_past_opportunities(db, today=TODAY) == 0   # nothing left to close


def test_future_opportunities_stay_open(db):
    search_service.close_past_opportunities(db, today=TODAY)
    assert search_service.get_opportunity(db, 2)["status"] == "Open"


def test_auto_closed_opportunity_rejects_sign_up(db):
    db.execute("UPDATE Opportunities SET date = '2026-12-01' WHERE opportunity_id = 2")
    db.commit()
    search_service.close_past_opportunities(db, today=TODAY)
    ok, message = registration_service.sign_up(db, 5, 2, today=TODAY)
    assert not ok
    assert "Closed" in message


def test_new_opportunity_in_the_past_is_rejected(db):
    data = {"title": "Old Event", "location": "Mafraq", "date": "2026-06-01",
            "hours_value": "2", "capacity": "10", "supervisor_id": "2"}
    ok, message = admin_service.add_opportunity(db, data, created_by=1, today=TODAY)
    assert not ok
    assert "past" in message


def test_sign_up_button_only_for_open_opportunities(client):
    sign_in(client, "2300900002")                       # Noor
    open_page = client.get("/opportunities/1").data
    full_page = client.get("/opportunities/3").data     # Book Sorting is Full
    assert b"Sign Up</button>" in open_page
    assert b"Sign-up closed" in full_page
    assert b"Sign Up</button>" not in full_page


def test_listing_shows_past_opportunity_as_closed(client, db_path):
    conn = get_db(db_path)
    conn.execute("UPDATE Opportunities SET date = '2020-01-01' WHERE opportunity_id = 2")
    conn.commit()
    conn.close()
    sign_in(client, "2300900001")
    html = client.get("/opportunities?q=blood").data
    assert b"badge-Closed" in html
