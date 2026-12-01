"""Flask backend for SpendWise – Personal Expense Tracker.

Provides the web dashboard route and JSON REST API endpoints for
creating, reading, updating, deleting, filtering, and summarizing expenses.
"""

from datetime import datetime
import math
import sqlite3

from flask import Flask, jsonify, render_template, request

import database

app = Flask(__name__)

# Ensure the SQLite database and expenses table exist at startup.
database.init_db()


def success_response(message, data=None, status_code=200):
    """Build a consistent JSON success response."""
    payload = {
        "success": True,
        "message": message,
        "data": data if data is not None else {},
    }
    return jsonify(payload), status_code


def error_response(message, status_code=400):
    """Build a consistent JSON error response."""
    return jsonify({"success": False, "message": message}), status_code


def parse_iso_date(date_str):
    """Validate and return a strict YYYY-MM-DD date string, or None if invalid."""
    if not isinstance(date_str, str):
        return None
    cleaned = date_str.strip()
    if len(cleaned) != 10:
        return None
    try:
        datetime.strptime(cleaned, "%Y-%m-%d")
        return cleaned
    except ValueError:
        return None


def parse_positive_int(raw_id):
    """Parse a positive integer ID from a route parameter, or return None."""
    try:
        value = int(raw_id)
        return value if value > 0 else None
    except (TypeError, ValueError):
        return None


def validate_expense_payload(payload):
    """Validate incoming JSON for creating or updating an expense.

    Returns (cleaned_dict, error_message). If valid, error_message is None.
    """
    if not isinstance(payload, dict):
        return None, "Request body must be a valid JSON object"

    raw_title = payload.get("title")
    if not isinstance(raw_title, str) or not raw_title.strip():
        return None, "Title is required"
    title = raw_title.strip()
    if len(title) > 200:
        return None, "Title must be 200 characters or fewer"

    raw_amount = payload.get("amount")
    if raw_amount is None or isinstance(raw_amount, bool) or raw_amount == "":
        return None, "Amount is required"
    try:
        amount = float(raw_amount)
    except (TypeError, ValueError):
        return None, "Amount must be a valid number"

    if not math.isfinite(amount) or amount <= 0:
        return None, "Amount must be greater than zero"

    raw_category = payload.get("category")
    if not isinstance(raw_category, str) or raw_category.strip() not in database.VALID_CATEGORIES:
        valid_list = ", ".join(database.VALID_CATEGORIES)
        return None, f"Category must be one of: {valid_list}"
    category = raw_category.strip()

    raw_date = payload.get("date")
    if not raw_date:
        return None, "Date is required"
    parsed_date = parse_iso_date(raw_date)
    if not parsed_date:
        return None, "Date must be in YYYY-MM-DD format"

    raw_note = payload.get("note", "")
    if raw_note is None:
        note = ""
    elif isinstance(raw_note, str):
        note = raw_note.strip()
    else:
        return None, "Note must be text"

    return {
        "title": title,
        "amount": amount,
        "category": category,
        "date": parsed_date,
        "note": note,
    }, None


@app.route("/")
def index():
    """Render the SpendWise dashboard page."""
    return render_template("index.html")


@app.route("/api/expenses", methods=["GET"])
def list_expenses():
    """Retrieve all expenses with optional category, date range, and title filters."""
    category = request.args.get("category", "").strip()
    start_date_raw = request.args.get("start_date", "").strip()
    end_date_raw = request.args.get("end_date", "").strip()
    title = request.args.get("title", "").strip()

    if category and category != "All" and category not in database.VALID_CATEGORIES:
        return error_response("Invalid category filter", 400)

    start_date = None
    if start_date_raw:
        start_date = parse_iso_date(start_date_raw)
        if not start_date:
            return error_response("Invalid From date format. Use YYYY-MM-DD", 400)

    end_date = None
    if end_date_raw:
        end_date = parse_iso_date(end_date_raw)
        if not end_date:
            return error_response("Invalid To date format. Use YYYY-MM-DD", 400)

    if start_date and end_date and start_date > end_date:
        return error_response("From date cannot be later than To date", 400)

    expenses = database.get_expenses(
        category=category or None,
        start_date=start_date,
        end_date=end_date,
        title=title or None,
    )
    return success_response("Expenses retrieved successfully", expenses, 200)


@app.route("/api/expenses", methods=["POST"])
def add_expense():
    """Create a new expense record."""
    payload = request.get_json(silent=True)
    cleaned, err = validate_expense_payload(payload)
    if err:
        return error_response(err, 400)

    expense = database.create_expense(
        title=cleaned["title"],
        amount=cleaned["amount"],
        category=cleaned["category"],
        date=cleaned["date"],
        note=cleaned["note"],
    )
    return success_response("Expense created successfully", expense, 201)


@app.route("/api/expenses/<expense_id>", methods=["PUT"])
def edit_expense(expense_id):
    """Update an existing expense record by ID."""
    parsed_id = parse_positive_int(expense_id)
    if parsed_id is None:
        return error_response("Invalid expense ID", 400)

    payload = request.get_json(silent=True)
    cleaned, err = validate_expense_payload(payload)
    if err:
        return error_response(err, 400)

    updated = database.update_expense(
        expense_id=parsed_id,
        title=cleaned["title"],
        amount=cleaned["amount"],
        category=cleaned["category"],
        date=cleaned["date"],
        note=cleaned["note"],
    )
    if updated is None:
        return error_response("Expense not found", 404)

    return success_response("Expense updated successfully", updated, 200)


@app.route("/api/expenses/<expense_id>", methods=["DELETE"])
def remove_expense(expense_id):
    """Delete an existing expense record by ID."""
    parsed_id = parse_positive_int(expense_id)
    if parsed_id is None:
        return error_response("Invalid expense ID", 400)

    deleted = database.delete_expense(parsed_id)
    if not deleted:
        return error_response("Expense not found", 404)

    return success_response("Expense deleted successfully", {"id": parsed_id}, 200)


@app.route("/api/summary/monthly", methods=["GET"])
def monthly_summary():
    """Return current-month total spending, count, and category breakdown."""
    month_param = request.args.get("month", "").strip()
    if month_param:
        if len(month_param) != 7:
            return error_response("Month must be in YYYY-MM format", 400)
        try:
            datetime.strptime(month_param, "%Y-%m")
        except ValueError:
            return error_response("Month must be in YYYY-MM format", 400)

    summary = database.get_monthly_summary(year_month=month_param or None)
    return success_response("Monthly summary retrieved successfully", summary, 200)


@app.errorhandler(sqlite3.Error)
def handle_database_error(_error):
    """Return a safe 500 response if an unexpected database error occurs."""
    return error_response("A database error occurred. Please try again.", 500)


# Also cover PostgreSQL errors when running against Postgres (e.g. on Vercel).
for _db_error in database.DB_ERRORS:
    app.register_error_handler(_db_error, handle_database_error)


@app.errorhandler(404)
def handle_not_found(_error):
    """Return JSON 404 for unknown API routes."""
    if request.path.startswith("/api/"):
        return error_response("Requested resource was not found", 404)
    return render_template("index.html"), 404


@app.errorhandler(405)
def handle_method_not_allowed(_error):
    """Return JSON 405 when an unsupported HTTP method is used."""
    return error_response("Method not allowed", 405)


@app.errorhandler(500)
def handle_internal_error(_error):
    """Return a safe 500 response without exposing stack traces."""
    return error_response("An unexpected server error occurred", 500)


if __name__ == "__main__":
    database.init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
