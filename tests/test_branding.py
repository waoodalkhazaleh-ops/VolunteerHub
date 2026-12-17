"""NFR-1 Usability — the official VolunteerHub logo is shown on every page."""
from conftest import sign_in


def test_logo_files_are_served(client):
    for path in ("/static/img/volunteerhub-logo.png", "/static/img/volunteerhub-logo-nav.png"):
        response = client.get(path)
        assert response.status_code == 200
        assert response.mimetype == "image/png"


def test_login_page_shows_full_logo(client):
    response = client.get("/login")
    assert b"img/volunteerhub-logo.png" in response.data


def test_navbar_logo_links_home_for_every_role(client):
    for university_id, page in [("2300900001", "/opportunities"),
                                ("S1001", "/supervisor/hours"),
                                ("A0001", "/admin")]:
        sign_in(client, university_id)
        html = client.get(page).data
        assert b"img/volunteerhub-logo-nav.png" in html
        assert b'class="navbar-brand vh-brand" href="/"' in html
        client.get("/logout")


def test_current_page_is_marked_active(client):
    sign_in(client, "2300900001")
    html = client.get("/my-registrations").data.decode()
    assert 'class="nav-link active"' in html
