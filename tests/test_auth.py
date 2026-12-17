"""FR-1 Authentication & Roles — AC-1, AC-2, AC-3 (NFR-3 Security)."""
from conftest import PASSWORD, sign_in

from src.auth import auth_service


def test_ac1_login_with_correct_credentials_returns_user(db):
    user = auth_service.login(db, "2300900001", PASSWORD)
    assert user is not None
    assert user["role"] == "Student"
    assert "password_hash" not in user          # the hash never leaves the service


def test_ac1_each_role_lands_on_its_own_dashboard(client):
    for university_id, page in [("2300900001", "/opportunities"),
                                ("S1001", "/supervisor/hours"),
                                ("A0001", "/admin")]:
        response = sign_in(client, university_id)
        assert response.status_code == 302
        assert response.headers["Location"].endswith(page)
        client.get("/logout")


def test_ac2_login_with_wrong_password_is_denied(db, client):
    assert auth_service.login(db, "2300900001", "wrong-password") is None
    response = sign_in(client, "2300900001", "wrong-password")
    assert response.status_code == 401
    assert b"Invalid university ID or password" in response.data


def test_ac2_unknown_or_empty_id_is_denied(db):
    assert auth_service.login(db, "9999999999", PASSWORD) is None
    assert auth_service.login(db, "", "") is None


def test_ac3_student_cannot_open_admin_page(client):
    sign_in(client, "2300900001")
    response = client.get("/admin", follow_redirects=True)
    assert b"Access denied" in response.data
    assert b"Manage Opportunities" not in response.data


def test_ac3_guest_is_sent_to_login(client):
    response = client.get("/my-registrations")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_passwords_are_stored_as_hashes(db):
    stored = db.execute("SELECT password_hash FROM Users WHERE university_id = 'A0001'").fetchone()[0]
    assert stored != PASSWORD
    assert stored.startswith("pbkdf2:sha256")
