# SpendWise – Personal Expense Tracker

Track. Analyze. Manage Your Money.

A lightweight full-stack personal expense management application built using Python, Flask, SQLite, HTML, CSS and JavaScript.

---

## 1. Project Overview

SpendWise is a lightweight personal expense management web application that enables users to record, edit, delete, filter, and analyze their daily expenses through a clean financial dashboard. It uses a Python Flask REST API on the backend, SQLite for persistent local storage, and Vanilla JavaScript with the Fetch API on the frontend.

## 2. Project Objectives

- Provide a simple, reliable, and beginner-friendly full-stack architecture without heavy frameworks.
- Support full CRUD (Create, Read, Update, Delete) operations for personal expenses.
- Deliver dynamic monthly spending summaries and category-wise breakdowns using SQL aggregation.
- Enforce strict input validation and safe parameterized queries on both client and server.
- Maintain clean Git history and complete documentation suitable for technical interviews.

## 3. Features

1. **Add Expense**: Record expenses with Title, Amount (INR ₹), Category (`Food`, `Transport`, `Shopping`, `Bills`, `Entertainment`, `Other`), Date (defaults to today), and optional Note.
2. **View All Expenses**: Responsive table sorted by newest date first, formatted in Indian Rupees (`en-IN`), with a friendly empty state.
3. **Edit & Delete Expenses**: Populate the form to edit any field with a Cancel Edit option, and delete records with a confirmation modal.
4. **Monthly Summary Dashboard**: Dynamically calculates total spending, total expense count, and category-wise breakdown for the current month using SQL `SUM`, `COUNT`, and `GROUP BY`.
5. **Filter Expenses**: Filter by Category, Date Range (`From` / `To`), and partial case-insensitive Title search, with combined backend SQL filtering and a Clear Filters button.

## 4. Technology Stack

- **Backend**: Python 3, Flask, Flask REST API, `sqlite3`
- **Frontend**: HTML5, CSS3, Vanilla JavaScript, Fetch API, JSON
- **Database**: SQLite (`instance/expenses.db`)
- **Version Control**: Git & GitHub

## 5. Why Flask Was Selected

- Minimal boilerplate: a complete REST API and template server fits cleanly in a single readable `app.py`.
- Built-in JSON helpers (`jsonify`, `request.get_json()`) and error handlers (`@app.errorhandler`).
- Easy to debug, test with `app.test_client()`, and explain in a 2-hour practical assessment.

## 6. Why SQLite Was Selected Instead of PostgreSQL

- **Zero server setup**: built into Python's standard library (`sqlite3`), requiring no external database daemon.
- **Persistent relational storage**: stores data in `instance/expenses.db` across application restarts.
- **Full SQL support**: supports parameterized queries, indexes, transactions, `GROUP BY`, and date filtering.
- **Assessment-ready**: ideal for a single-user local application within a 2-hour coding test.

## 7. Project Folder Structure

```text
spendwise-expense-tracker/
├── app.py                  # Flask application and REST API endpoints
├── database.py             # SQLite initialization, CRUD, filtering, and aggregation
├── requirements.txt        # Python dependencies (Flask)
├── README.md               # Project documentation
├── .gitignore              # Excludes venv, __pycache__, and *.db files
├── instance/
│   └── expenses.db         # Auto-generated SQLite database (ignored by Git)
├── templates/
│   └── index.html          # Main SpendWise dashboard page
└── static/
    ├── css/
    │   └── style.css       # Responsive dashboard styling
    └── js/
        └── app.js          # Fetch API integration, DOM updates, and validation
```

## 8. Installation Instructions

Clone the repository and navigate into the project folder:

```bash
git clone https://github.com/Karthi2001MCA/spendwise-expense-tracker.git
cd spendwise-expense-tracker
```

## 9. Virtual Environment Setup

Create and activate a Python virtual environment:

**Windows (PowerShell / CMD):**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

## 10. Dependency Installation

```bash
pip install -r requirements.txt
```

## 11. Application Startup Command

```bash
python app.py
```

Then open your browser at: **http://127.0.0.1:5000**

## 12. Database Schema

SQLite database file: `instance/expenses.db`

Table: `expenses`

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique expense ID |
| `title` | `TEXT` | `NOT NULL` | Short expense description |
| `amount` | `REAL` | `NOT NULL` | Expense amount in INR |
| `category` | `TEXT` | `NOT NULL` | One of the 6 predefined categories |
| `date` | `TEXT` | `NOT NULL` | ISO date (`YYYY-MM-DD`) |
| `note` | `TEXT` | Nullable | Optional extra details |
| `created_at` | `TEXT` | Nullable | UTC creation timestamp |
| `updated_at` | `TEXT` | Nullable | UTC last-updated timestamp |

Indexes:
- `idx_expenses_date` on `expenses (date DESC)`
- `idx_expenses_category` on `expenses (category)`

## 13. REST API Documentation

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/expenses` | List expenses (optional `category`, `start_date`, `end_date`, `title`) | `200`, `400`, `500` |
| `POST` | `/api/expenses` | Create a new expense | `201`, `400`, `500` |
| `PUT` | `/api/expenses/<id>` | Update an existing expense | `200`, `400`, `404`, `500` |
| `DELETE` | `/api/expenses/<id>` | Delete an existing expense | `200`, `400`, `404`, `500` |
| `GET` | `/api/summary/monthly` | Current month total, count, and category breakdown | `200`, `400`, `500` |

## 14. API Request and Response Examples

**Create Expense (`POST /api/expenses`):**

Request:
```json
{
  "title": "Coffee at Starbucks",
  "amount": 250.50,
  "category": "Food",
  "date": "2026-12-01",
  "note": "Morning coffee"
}
```

Success Response (`201 Created`):
```json
{
  "success": true,
  "message": "Expense created successfully",
  "data": {
    "id": 1,
    "title": "Coffee at Starbucks",
    "amount": 250.5,
    "category": "Food",
    "date": "2026-12-01",
    "note": "Morning coffee",
    "created_at": "2026-12-01T05:50:00Z",
    "updated_at": "2026-12-01T05:50:00Z"
  }
}
```

Error Response (`400 Bad Request`):
```json
{
  "success": false,
  "message": "Amount must be greater than zero"
}
```

**Monthly Summary (`GET /api/summary/monthly`):**

```json
{
  "success": true,
  "message": "Monthly summary retrieved successfully",
  "data": {
    "month": "2026-12",
    "total_spending": 250.5,
    "total_expenses": 1,
    "category_breakdown": [
      { "category": "Food", "total": 250.5, "count": 1 },
      { "category": "Transport", "total": 0.0, "count": 0 },
      { "category": "Shopping", "total": 0.0, "count": 0 },
      { "category": "Bills", "total": 0.0, "count": 0 },
      { "category": "Entertainment", "total": 0.0, "count": 0 },
      { "category": "Other", "total": 0.0, "count": 0 }
    ]
  }
}
```

## 15. Frontend–Backend Communication

- Flask serves `templates/index.html` on `GET /`.
- `static/js/app.js` uses the browser's `fetch()` API to send and receive JSON from `/api/expenses` and `/api/summary/monthly`.
- After every create, update, or delete operation, the frontend refreshes both the filtered expense list and the monthly summary without reloading the page.

## 16. Input Validation

- **Client-side (`app.js`)**: Checks required fields, positive finite amounts, valid categories, and valid `From`/`To` date ranges before sending requests.
- **Server-side (`app.py`)**: Independently validates every field (rejecting empty titles, `0`/negative/`NaN`/`Infinity`/boolean amounts, invalid categories, invalid `YYYY-MM-DD` dates, `start_date > end_date`, and non-integer IDs).

## 17. Error Handling

- Centralized Flask `@app.errorhandler` handlers catch `sqlite3.Error`, `404`, `405`, and `500` errors and return clean JSON messages without exposing internal stack traces or database details.
- Frontend `apiRequest()` checks `response.ok` and `payload.success`, displaying clear error banners to the user.

## 18. GitHub Workflow

Common Git commands used to maintain this repository:

- **Check current status** (shows modified, staged, and untracked files):
  ```bash
  git status
  ```
- **View commit history** (shows a compact one-line list of commits):
  ```bash
  git log --oneline
  ```
- **Add changes** (stages all modified/new files for the next commit):
  ```bash
  git add .
  ```
- **Commit** (saves a permanent snapshot of staged changes with a message):
  ```bash
  git commit -m "Your commit message"
  ```
- **Push** (uploads local `main` branch commits to GitHub):
  ```bash
  git push origin main
  ```
- **Pull** (downloads and merges the latest `main` branch changes from GitHub):
  ```bash
  git pull origin main
  ```

## 19. Completed Features

- Add Expense with validation and instant dashboard refresh
- View All Expenses sorted newest-first with Indian Rupee (`₹`) formatting
- Edit Expense with form pre-population and Cancel Edit
- Delete Expense with confirmation modal and missing-ID handling
- Dynamic Current-Month Summary (total spending, count, category breakdown)
- Multi-criteria backend SQL filtering (Category, From/To Date, Title search, Clear Filters)

## 20. Skipped Features and Reasons

- **User authentication, charts library, CSV export**: Intentionally omitted to keep the application lightweight, dependency-minimal, and achievable within a 2-hour practical coding assessment.

## 21. Known Limitations

- Single-user local SQLite storage (no multi-user login).
- Monthly summary displays the current calendar month by default (though `/api/summary/monthly?month=YYYY-MM` supports querying any month via API).
- Automated browser UI testing requires Chrome DevTools MCP; backend API and SQLite persistence were verified via automated tests and live HTTP checks.
