"""API tests for SpendWise, organised by codepath (see coverage audit)."""

import sqlite3

import pytest

import database

VALID = {
    "title": "Groceries",
    "amount": 499.5,
    "category": "Food",
    "date": "2026-11-10",
    "note": "weekly",
}


def payload(**overrides):
    data = dict(VALID)
    data.update(overrides)
    return data


# --- Create + validation -----------------------------------------------------


def test_create_expense_returns_201_and_cleaned_record(client):
    resp = client.post(
        "/api/expenses",
        json=payload(title="  Groceries  ", category=" Food ", note="  weekly  ", amount="499.50"),
    )
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["success"] is True
    rec = body["data"]
    assert rec["id"] > 0
    assert rec["title"] == "Groceries"
    assert rec["category"] == "Food"
    assert rec["note"] == "weekly"
    assert rec["amount"] == 499.5
    assert rec["created_at"] and rec["created_at"] == rec["updated_at"]


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"title": ""}, "Title is required"),
        ({"title": "   "}, "Title is required"),
        ({"title": 123}, "Title is required"),
        ({"title": "x" * 201}, "Title must be 200 characters or fewer"),
        ({"amount": None}, "Amount is required"),
        ({"amount": ""}, "Amount is required"),
        ({"amount": True}, "Amount is required"),
        ({"amount": "abc"}, "Amount must be a valid number"),
        ({"amount": [1]}, "Amount must be a valid number"),
        ({"amount": 0}, "Amount must be greater than zero"),
        ({"amount": -5}, "Amount must be greater than zero"),
        ({"amount": "nan"}, "Amount must be greater than zero"),
        ({"amount": "inf"}, "Amount must be greater than zero"),
        ({"category": "food"}, "Category must be one of"),
        ({"category": "Travel"}, "Category must be one of"),
        ({"category": None}, "Category must be one of"),
        ({"date": ""}, "Date is required"),
        ({"date": "2026-02-30"}, "Date must be in YYYY-MM-DD format"),
        ({"date": "2026-2-5"}, "Date must be in YYYY-MM-DD format"),
        ({"date": "15/11/2026"}, "Date must be in YYYY-MM-DD format"),
        ({"date": 20261115}, "Date must be in YYYY-MM-DD format"),
        ({"note": 42}, "Note must be text"),
    ],
)
def test_create_rejects_invalid_fields(client, overrides, message):
    resp = client.post("/api/expenses", json=payload(**overrides))
    assert resp.status_code == 400
    body = resp.get_json()
    assert body["success"] is False
    assert body["message"].startswith(message)


def test_create_accepts_boundary_title_and_null_note(client):
    resp = client.post("/api/expenses", json=payload(title="x" * 200, note=None))
    assert resp.status_code == 201
    assert resp.get_json()["data"]["note"] == ""


def test_create_without_note_key_defaults_to_empty(client):
    data = payload()
    del data["note"]
    resp = client.post("/api/expenses", json=data)
    assert resp.status_code == 201
    assert resp.get_json()["data"]["note"] == ""


@pytest.mark.parametrize(
    "kwargs",
    [
        {"data": "not json", "content_type": "text/plain"},
        {"data": "{broken", "content_type": "application/json"},
        {"json": ["a", "list"]},
    ],
)
def test_create_rejects_non_object_body(client, kwargs):
    resp = client.post("/api/expenses", **kwargs)
    assert resp.status_code == 400
    assert resp.get_json()["message"] == "Request body must be a valid JSON object"


# --- Read + filters ----------------------------------------------------------


def test_list_empty(client):
    resp = client.get("/api/expenses")
    assert resp.status_code == 200
    assert resp.get_json()["data"] == []


def test_list_orders_by_date_desc_then_id_desc(client, make_expense):
    a = make_expense(title="A", date="2026-11-01")
    b = make_expense(title="B", date="2026-11-20")
    c = make_expense(title="C", date="2026-11-20")
    ids = [e["id"] for e in client.get("/api/expenses").get_json()["data"]]
    assert ids == [c["id"], b["id"], a["id"]]


def test_filter_by_category_and_all(client, make_expense):
    make_expense(category="Food")
    make_expense(category="Bills")
    food = client.get("/api/expenses?category=Food").get_json()["data"]
    assert [e["category"] for e in food] == ["Food"]
    assert len(client.get("/api/expenses?category=All").get_json()["data"]) == 2


def test_filter_rejects_unknown_category(client):
    resp = client.get("/api/expenses?category=food")
    assert resp.status_code == 400
    assert resp.get_json()["message"] == "Invalid category filter"


def test_filter_by_date_range_inclusive(client, make_expense):
    make_expense(title="before", date="2026-10-31")
    make_expense(title="start", date="2026-11-01")
    make_expense(title="end", date="2026-11-30")
    make_expense(title="after", date="2026-12-01")
    data = client.get(
        "/api/expenses?start_date=2026-11-01&end_date=2026-11-30"
    ).get_json()["data"]
    assert sorted(e["title"] for e in data) == ["end", "start"]


def test_filter_start_only_and_end_only(client, make_expense):
    make_expense(title="old", date="2026-01-01")
    make_expense(title="new", date="2026-12-01")
    assert [e["title"] for e in client.get("/api/expenses?start_date=2026-06-01").get_json()["data"]] == ["new"]
    assert [e["title"] for e in client.get("/api/expenses?end_date=2026-06-01").get_json()["data"]] == ["old"]


@pytest.mark.parametrize(
    "query, message",
    [
        ("start_date=2026-13-01", "Invalid From date format. Use YYYY-MM-DD"),
        ("end_date=yesterday", "Invalid To date format. Use YYYY-MM-DD"),
        ("start_date=2026-12-01&end_date=2026-11-01", "From date cannot be later than To date"),
    ],
)
def test_filter_rejects_bad_dates(client, query, message):
    resp = client.get(f"/api/expenses?{query}")
    assert resp.status_code == 400
    assert resp.get_json()["message"] == message


def test_filter_by_title_is_partial_and_case_insensitive(client, make_expense):
    make_expense(title="Uber to Office")
    make_expense(title="Dinner")
    data = client.get("/api/expenses?title=UBER").get_json()["data"]
    assert [e["title"] for e in data] == ["Uber to Office"]


def test_filters_combine(client, make_expense):
    make_expense(title="Pizza", category="Food", date="2026-11-05")
    make_expense(title="Pizza", category="Food", date="2026-10-05")
    make_expense(title="Pizza", category="Other", date="2026-11-05")
    data = client.get(
        "/api/expenses?title=pizza&category=Food&start_date=2026-11-01"
    ).get_json()["data"]
    assert len(data) == 1
    assert data[0]["date"] == "2026-11-05"


@pytest.mark.parametrize(
    "search, expected",
    [
        ("%", ["50% off sale"]),
        ("50%", ["50% off sale"]),
        ("_", ["a_b charge", "file_name fee"]),
        ("a_b", ["a_b charge"]),
        ("\\", ["back\\slash"]),
    ],
)
def test_title_filter_treats_special_characters_literally(client, make_expense, search, expected):
    for title in ["Rent", "Rs 500 dinner", "50% off sale", "file_name fee", "a_b charge", "aXb charge", "back\\slash"]:
        make_expense(title=title)
    data = client.get("/api/expenses", query_string={"title": search}).get_json()["data"]
    assert [e["title"] for e in data] == expected


# --- Update ------------------------------------------------------------------


def test_update_expense(client, make_expense):
    rec = make_expense()
    resp = client.put(
        f"/api/expenses/{rec['id']}",
        json=payload(title="Updated", amount=10, category="Bills", date="2026-11-11", note=""),
    )
    assert resp.status_code == 200
    updated = resp.get_json()["data"]
    assert updated["title"] == "Updated"
    assert updated["amount"] == 10
    assert updated["category"] == "Bills"
    assert updated["created_at"] == rec["created_at"]
    stored = client.get("/api/expenses").get_json()["data"]
    assert stored == [updated]


def test_update_missing_expense_returns_404(client):
    resp = client.put("/api/expenses/9999", json=payload())
    assert resp.status_code == 404
    assert resp.get_json()["message"] == "Expense not found"


@pytest.mark.parametrize("bad_id", ["0", "-1", "abc", "1.5"])
def test_update_rejects_invalid_id(client, bad_id):
    resp = client.put(f"/api/expenses/{bad_id}", json=payload())
    assert resp.status_code == 400
    assert resp.get_json()["message"] == "Invalid expense ID"


def test_update_validates_payload(client, make_expense):
    rec = make_expense()
    resp = client.put(f"/api/expenses/{rec['id']}", json=payload(amount=0))
    assert resp.status_code == 400
    # original record unchanged
    assert client.get("/api/expenses").get_json()["data"][0]["amount"] == rec["amount"]


# --- Delete ------------------------------------------------------------------


def test_delete_expense(client, make_expense):
    rec = make_expense()
    resp = client.delete(f"/api/expenses/{rec['id']}")
    assert resp.status_code == 200
    assert resp.get_json()["data"] == {"id": rec["id"]}
    assert client.get("/api/expenses").get_json()["data"] == []
    # second delete is a 404
    again = client.delete(f"/api/expenses/{rec['id']}")
    assert again.status_code == 404
    assert again.get_json()["message"] == "Expense not found"


@pytest.mark.parametrize("bad_id", ["0", "abc"])
def test_delete_rejects_invalid_id(client, bad_id):
    resp = client.delete(f"/api/expenses/{bad_id}")
    assert resp.status_code == 400
    assert resp.get_json()["message"] == "Invalid expense ID"


# --- Monthly summary ---------------------------------------------------------


def test_monthly_summary_for_given_month(client, make_expense):
    make_expense(amount=100, category="Food", date="2026-11-01")
    make_expense(amount=50.5, category="Food", date="2026-11-30")
    make_expense(amount=200, category="Bills", date="2026-11-15")
    make_expense(amount=999, category="Bills", date="2026-10-31")  # other month
    resp = client.get("/api/summary/monthly?month=2026-11")
    assert resp.status_code == 200
    s = resp.get_json()["data"]
    assert s["month"] == "2026-11"
    assert s["total_spending"] == pytest.approx(350.5)
    assert s["total_expenses"] == 3
    breakdown = {row["category"]: row for row in s["category_breakdown"]}
    assert list(breakdown) == list(database.VALID_CATEGORIES)
    assert breakdown["Food"]["total"] == pytest.approx(150.5)
    assert breakdown["Food"]["count"] == 2
    assert breakdown["Bills"]["count"] == 1
    assert breakdown["Transport"] == {"category": "Transport", "total": 0, "count": 0}


def test_monthly_summary_defaults_to_current_month(client, make_expense):
    from datetime import datetime

    this_month = datetime.now().strftime("%Y-%m")
    make_expense(amount=75, date=f"{this_month}-01")
    s = client.get("/api/summary/monthly").get_json()["data"]
    assert s["month"] == this_month
    assert s["total_spending"] == 75
    assert s["total_expenses"] == 1


def test_monthly_summary_empty_month(client):
    s = client.get("/api/summary/monthly?month=2000-01").get_json()["data"]
    assert s["total_spending"] == 0
    assert s["total_expenses"] == 0
    assert all(row["count"] == 0 for row in s["category_breakdown"])


@pytest.mark.parametrize("month", ["2026-1", "2026-13", "Nov-26", "2026/11"])
def test_monthly_summary_rejects_bad_month(client, month):
    resp = client.get(f"/api/summary/monthly?month={month}")
    assert resp.status_code == 400
    assert resp.get_json()["message"] == "Month must be in YYYY-MM format"


# --- Pages and error handlers ------------------------------------------------


def test_index_page_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"SpendWise" in resp.data


def test_unknown_api_route_returns_json_404(client):
    resp = client.get("/api/nope")
    assert resp.status_code == 404
    assert resp.get_json() == {"success": False, "message": "Requested resource was not found"}


def test_unknown_page_route_returns_html_404(client):
    resp = client.get("/some/page")
    assert resp.status_code == 404
    assert resp.content_type.startswith("text/html")


def test_unsupported_method_returns_json_405(client):
    resp = client.patch("/api/expenses")
    assert resp.status_code == 405
    assert resp.get_json()["message"] == "Method not allowed"


def test_database_error_returns_safe_500(client, monkeypatch):
    def boom(**_kwargs):
        raise sqlite3.OperationalError("disk I/O error at /secret/path")

    monkeypatch.setattr(database, "get_expenses", boom)
    resp = client.get("/api/expenses")
    assert resp.status_code == 500
    body = resp.get_json()
    assert body["message"] == "A database error occurred. Please try again."
    assert "secret" not in resp.get_data(as_text=True)


def test_unexpected_error_returns_safe_500(client, monkeypatch):
    def boom(**_kwargs):
        raise RuntimeError("internal detail")

    monkeypatch.setattr(database, "get_monthly_summary", boom)
    client.application.config["PROPAGATE_EXCEPTIONS"] = False
    try:
        resp = client.get("/api/summary/monthly")
    finally:
        client.application.config["PROPAGATE_EXCEPTIONS"] = None
    assert resp.status_code == 500
    assert resp.get_json()["message"] == "An unexpected server error occurred"
    assert "internal detail" not in resp.get_data(as_text=True)


# --- Data layer --------------------------------------------------------------


def test_init_db_is_idempotent(db_file):
    database.init_db()
    database.init_db()
    assert database.get_expenses() == []


def test_get_expense_by_id_missing_returns_none(db_file):
    assert database.get_expense_by_id(12345) is None


def test_update_expense_missing_returns_none(db_file):
    assert database.update_expense(999, "t", 1.0, "Food", "2026-11-01") is None


def test_real_database_file_untouched(client, make_expense, db_file):
    assert db_file != database.DEFAULT_DB_PATH
