"""FR-2 Browse & Search — AC-4 (and a student sees only their own data)."""
from src.catalog import search_service


def test_ac4_search_by_keyword_lists_only_matching(db):
    results = search_service.search_opportunities(db, q="blood")
    assert [r["title"] for r in results] == ["Blood Donation Campaign"]


def test_ac4_filter_by_status_and_location(db):
    open_ones = search_service.search_opportunities(db, status="Open")
    assert {r["status"] for r in open_ones} == {"Open"}
    assert len(open_ones) == 2

    library = search_service.search_opportunities(db, location="library")
    assert [r["title"] for r in library] == ["Library Book Sorting"]


def test_ac4_filter_by_date(db):
    results = search_service.search_opportunities(db, date="2027-03-10")
    assert [r["title"] for r in results] == ["Campus Tree Planting Day"]


def test_search_with_no_match_returns_empty_list(db):
    assert search_service.search_opportunities(db, q="does-not-exist") == []


def test_search_input_is_not_injected(db):
    # A quote in the keyword must not break the SQL query (parameters, not string building)
    assert search_service.search_opportunities(db, q="' OR 1=1 --") == []


def test_details_show_seats_left(db):
    opp = search_service.get_opportunity(db, 1)
    assert opp["supervisor_name"] == "Dr. Ahmad Saleh"
    assert opp["seats_left"] == 19            # capacity 20, Sara registered


def test_student_sees_only_own_registrations(db):
    sara = search_service.my_registrations(db, 4)
    assert len(sara) == 3
    noor = search_service.my_registrations(db, 5)
    assert [r["title"] for r in noor] == ["Orphanage Visit"]


def test_approved_total_counts_only_approved_hours(db):
    assert search_service.approved_total(db, 4) == 2.5   # Sara: 2.5 approved
    assert search_service.approved_total(db, 5) == 0     # Noor: only submitted
