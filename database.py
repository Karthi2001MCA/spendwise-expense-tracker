"""Database module for SpendWise – Personal Expense Tracker.

Handles connection management, schema initialization, and all
parameterized CRUD, filtering, and monthly aggregation queries.

Storage backend:
- If ``DATABASE_URL`` (or ``POSTGRES_URL``) is set, PostgreSQL is used
  (e.g. Neon on Vercel).
- Otherwise SQLite is used at ``instance/expenses.db`` for local development.
  On Vercel without a database URL, SQLite falls back to ``/tmp`` (temporary).
"""

from contextlib import contextmanager
from datetime import datetime, timezone
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

DATABASE_URL = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL")
USE_POSTGRES = bool(DATABASE_URL)

if os.environ.get("VERCEL") and not USE_POSTGRES:
    # Vercel's filesystem is read-only except /tmp, which is wiped on restart.
    DEFAULT_DB_PATH = "/tmp/expenses.db"
else:
    DEFAULT_DB_PATH = os.path.join(INSTANCE_DIR, "expenses.db")

if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row

    # Database error types the Flask app should turn into a safe 500 response.
    DB_ERRORS = (sqlite3.Error, psycopg.Error)
else:
    DB_ERRORS = (sqlite3.Error,)

VALID_CATEGORIES = (
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Other",
)


def _current_timestamp():
    """Return the current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sql(query):
    """Adapt '?' placeholders to the active driver ('%s' for PostgreSQL)."""
    return query.replace("?", "%s") if USE_POSTGRES else query


@contextmanager
def get_connection(db_path=DEFAULT_DB_PATH):
    """Yield a database connection with dict-style row access and close it on exit."""
    if USE_POSTGRES:
        conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    else:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path=DEFAULT_DB_PATH):
    """Create the expenses table and helpful indexes if they do not exist."""
    if USE_POSTGRES:
        id_column = "id SERIAL PRIMARY KEY"
        amount_type = "DOUBLE PRECISION"
    else:
        id_column = "id INTEGER PRIMARY KEY AUTOINCREMENT"
        amount_type = "REAL"

    with get_connection(db_path) as conn:
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS expenses (
                {id_column},
                title TEXT NOT NULL,
                amount {amount_type} NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                note TEXT,
                created_at TEXT,
                updated_at TEXT
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_date ON expenses (date DESC)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_expenses_category ON expenses (category)"
        )
        conn.commit()


def _row_to_dict(row):
    """Convert a database row into a plain Python dictionary."""
    if row is None:
        return None
    return {
        "id": row["id"],
        "title": row["title"],
        "amount": row["amount"],
        "category": row["category"],
        "date": row["date"],
        "note": row["note"] if row["note"] is not None else "",
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def get_expenses(
    category=None,
    start_date=None,
    end_date=None,
    title=None,
    db_path=DEFAULT_DB_PATH,
):
    """Retrieve expenses ordered by newest date first, with optional SQL filters."""
    query = (
        "SELECT id, title, amount, category, date, note, created_at, updated_at "
        "FROM expenses WHERE 1=1"
    )
    params = []

    if category and category != "All":
        query += " AND category = ?"
        params.append(category)

    if start_date:
        query += " AND date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND date <= ?"
        params.append(end_date)

    if title:
        # Escape LIKE wildcards so '%' and '_' in the search text match literally.
        # Backslash is escaped first because it is the escape character itself.
        escaped = (
            title.lower()
            .replace("\\", "\\\\")
            .replace("%", "\\%")
            .replace("_", "\\_")
        )
        query += " AND LOWER(title) LIKE ? ESCAPE '\\'"
        params.append(f"%{escaped}%")

    query += " ORDER BY date DESC, id DESC"

    with get_connection(db_path) as conn:
        rows = conn.execute(_sql(query), params).fetchall()
        return [_row_to_dict(row) for row in rows]


def get_expense_by_id(expense_id, db_path=DEFAULT_DB_PATH):
    """Fetch a single expense record by its primary key ID."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            _sql(
                """
                SELECT id, title, amount, category, date, note, created_at, updated_at
                FROM expenses
                WHERE id = ?
                """
            ),
            (expense_id,),
        ).fetchone()
        return _row_to_dict(row)


def create_expense(title, amount, category, date, note="", db_path=DEFAULT_DB_PATH):
    """Insert a new expense and return the created record."""
    now = _current_timestamp()
    clean_note = note.strip() if note else ""
    insert_sql = """
        INSERT INTO expenses (title, amount, category, date, note, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    params = (title, amount, category, date, clean_note, now, now)

    with get_connection(db_path) as conn:
        if USE_POSTGRES:
            cursor = conn.execute(_sql(insert_sql + " RETURNING id"), params)
            new_id = cursor.fetchone()["id"]
        else:
            cursor = conn.execute(insert_sql, params)
            new_id = cursor.lastrowid
        conn.commit()

    return get_expense_by_id(new_id, db_path=db_path)


def update_expense(
    expense_id, title, amount, category, date, note="", db_path=DEFAULT_DB_PATH
):
    """Update an existing expense by ID. Returns updated dict or None if missing."""
    now = _current_timestamp()
    clean_note = note.strip() if note else ""

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            _sql(
                """
                UPDATE expenses
                SET title = ?, amount = ?, category = ?, date = ?, note = ?, updated_at = ?
                WHERE id = ?
                """
            ),
            (title, amount, category, date, clean_note, now, expense_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None

    return get_expense_by_id(expense_id, db_path=db_path)


def delete_expense(expense_id, db_path=DEFAULT_DB_PATH):
    """Delete an expense by ID. Returns True if a row was deleted, else False."""
    with get_connection(db_path) as conn:
        cursor = conn.execute(_sql("DELETE FROM expenses WHERE id = ?"), (expense_id,))
        conn.commit()
        return cursor.rowcount > 0


def get_monthly_summary(year_month=None, db_path=DEFAULT_DB_PATH):
    """Calculate total spending, expense count, and category breakdown for a month.

    Defaults to the current local month in YYYY-MM format.
    """
    if not year_month:
        year_month = datetime.now().strftime("%Y-%m")

    with get_connection(db_path) as conn:
        totals_row = conn.execute(
            _sql(
                """
                SELECT
                    COALESCE(SUM(amount), 0) AS total_amount,
                    COUNT(*) AS expense_count
                FROM expenses
                WHERE substr(date, 1, 7) = ?
                """
            ),
            (year_month,),
        ).fetchone()

        category_rows = conn.execute(
            _sql(
                """
                SELECT
                    category,
                    COALESCE(SUM(amount), 0) AS total_amount,
                    COUNT(*) AS expense_count
                FROM expenses
                WHERE substr(date, 1, 7) = ?
                GROUP BY category
                """
            ),
            (year_month,),
        ).fetchall()

    totals_by_category = {
        row["category"]: {
            "total": row["total_amount"],
            "count": row["expense_count"],
        }
        for row in category_rows
    }

    category_breakdown = []
    for category in VALID_CATEGORIES:
        stats = totals_by_category.get(category, {"total": 0.0, "count": 0})
        category_breakdown.append(
            {
                "category": category,
                "total": stats["total"],
                "count": stats["count"],
            }
        )

    return {
        "month": year_month,
        "total_spending": totals_row["total_amount"],
        "total_expenses": totals_row["expense_count"],
        "category_breakdown": category_breakdown,
    }
