"""Data access helpers (Data Tier).

get_db()  -> opens a SQLite connection with foreign keys enabled.
init_db() -> creates the 4 tables from database/schema.sql and loads database/seed.sql.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DEFAULT_DB_PATH = os.path.join(DATABASE_DIR, "volunteerhub.db")
SCHEMA_PATH = os.path.join(DATABASE_DIR, "schema.sql")
SEED_PATH = os.path.join(DATABASE_DIR, "seed.sql")


def get_db(path=DEFAULT_DB_PATH):
    """Open a connection; rows behave like dicts (row['title'])."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _run_sql_file(conn, file_path):
    with open(file_path, encoding="utf-8") as f:
        conn.executescript(f.read())


def init_db(path=DEFAULT_DB_PATH, seed=True):
    """Create (or reset) the database and return an open connection."""
    conn = get_db(path)
    _run_sql_file(conn, SCHEMA_PATH)
    if seed:
        _run_sql_file(conn, SEED_PATH)
    conn.commit()
    return conn


if __name__ == "__main__":
    init_db()
    print(f"Database created at {DEFAULT_DB_PATH}")
