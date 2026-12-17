"""Shared test fixtures: every test gets a fresh database built from schema.sql + seed.sql.

Seed data used by the tests (see database/seed.sql):
  users:  1 Admin (A0001) | 2 Dr. Ahmad, 3 Dr. Huda (Supervisors) | 4 Sara, 5 Noor, 6 Lina, 7 Rama (Students)
  opportunities: 1 Tree Planting (Open, 2027-03-10)   2 Blood Donation (Open, 2027-03-15)
                 3 Book Sorting (Full, capacity 2)     4 Orphanage Visit (Closed, 2026-11-28, Dr. Ahmad)
                 5 Food Bank (Closed, Dr. Huda)
  hours: record 1 = Noor, Submitted (opportunity 4)   record 2 = Sara, Approved 2.5 h (opportunity 5)
All passwords: 123456
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.app import create_app  # noqa: E402
from src.db import init_db  # noqa: E402

PASSWORD = "123456"
TODAY = "2027-01-01"           # fixed "today": opportunities 1-3 are in the future, 4-5 in the past


@pytest.fixture
def db_path(tmp_path):
    path = str(tmp_path / "test.db")
    init_db(path).close()
    return path


@pytest.fixture
def db(db_path):
    from src.db import get_db
    conn = get_db(db_path)
    yield conn
    conn.close()


@pytest.fixture
def client(db_path):
    app = create_app(db_path)
    app.config["TESTING"] = True
    return app.test_client()


def sign_in(client, university_id, password=PASSWORD):
    return client.post("/login", data={"university_id": university_id, "password": password})
