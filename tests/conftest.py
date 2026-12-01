"""Shared pytest fixtures for SpendWise.

Every database function binds ``db_path=DEFAULT_DB_PATH`` at definition time,
so patching the constant would not redirect them. Instead we patch
``database.get_connection`` so all queries hit a throwaway SQLite file and the
real ``instance/expenses.db`` is never touched.
"""

from contextlib import contextmanager
import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database  # noqa: E402
from app import app as flask_app  # noqa: E402


@pytest.fixture
def db_file(tmp_path, monkeypatch):
    path = str(tmp_path / "test_expenses.db")

    @contextmanager
    def temp_connection(db_path=None):
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    monkeypatch.setattr(database, "get_connection", temp_connection)
    database.init_db()
    return path


@pytest.fixture
def client(db_file):
    flask_app.config.update(TESTING=True)
    with flask_app.test_client() as c:
        yield c


@pytest.fixture
def make_expense(client):
    """POST an expense, overriding defaults with kwargs, and return the record."""

    def _make(**overrides):
        payload = {
            "title": "Lunch",
            "amount": 150,
            "category": "Food",
            "date": "2026-11-15",
            "note": "",
        }
        payload.update(overrides)
        resp = client.post("/api/expenses", json=payload)
        assert resp.status_code == 201, resp.get_json()
        return resp.get_json()["data"]

    return _make
