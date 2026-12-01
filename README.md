# SpendWise – Personal Expense Tracker

Track. Analyze. Manage Your Money.

A lightweight full-stack personal expense management application built using Python, Flask, SQLite, HTML, CSS and JavaScript.

**Live demo:** https://spendwise-expense-tracker-chi-seven.vercel.app (hosted on Vercel with a Neon PostgreSQL database, pre-loaded with sample data)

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
- **Database**: SQLite (`instance/expenses.db`) locally; PostgreSQL (Neon, via `psycopg`) in production
- **Hosting**: Vercel (Python serverless functions)
- **Testing**: pytest, pytest-cov, Playwright (browser testing)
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

> **Production note:** Vercel's serverless functions have no permanent disk, so a SQLite file there would be wiped on every restart. When a `DATABASE_URL` environment variable is present, `database.py` switches to PostgreSQL automatically; locally (no `DATABASE_URL`) it keeps using SQLite. The same SQL queries run on both. See [Deployment](#14-deployment-vercel--neon-postgresql).

## 7. Project Folder Structure

```text
spendwise-expense-tracker/
├── app.py                  # Flask application and REST API endpoints
├── database.py             # SQLite initialization, CRUD, filtering, and aggregation
├── seed.py                 # Loads 23 sample expenses for demos (safe to re-run)
├── requirements.txt        # Python dependencies (Flask, psycopg for PostgreSQL)
├── requirements-dev.txt    # Test dependencies (pytest, pytest-cov)
├── README.md               # Project documentation
├── .gitignore              # Excludes venv, __pycache__, and *.db files
├── .vercelignore           # Keeps venv, tests, and local database out of Vercel uploads
├── instance/
│   └── expenses.db         # Auto-generated SQLite database (ignored by Git)
├── templates/
│   └── index.html          # Main SpendWise dashboard page
├── static/
│   ├── favicon.svg         # Browser tab icon (₹ logo)
│   ├── css/
│   │   └── style.css       # Responsive dashboard styling
│   └── js/
│       └── app.js          # Fetch API integration, DOM updates, and validation
└── tests/
    ├── conftest.py         # Fixtures: Flask test client + temporary database
    └── test_api.py         # 71 API tests (CRUD, validation, filters, summary, errors)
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

## 12. Loading Sample Data

To fill the dashboard with realistic demo expenses (23 records across October–December 2026, covering all six categories):

```bash
python seed.py
```

The script is safe to run more than once: an expense is skipped if one with the same title and date already exists.

## 13. Running Tests

Install the test dependencies and run the suite:

```bash
pip install -r requirements-dev.txt
python -m pytest tests -q
```

With branch coverage:

```bash
python -m pytest tests --cov=app --cov=database --cov-branch --cov-report=term-missing
```

- **71 tests**, all passing, with **99% line and branch coverage** (only the `if __name__ == "__main__"` startup lines are not covered).
- Tests use Flask's `app.test_client()` against a **temporary SQLite file**, so your real `instance/expenses.db` is never touched.
- Covered areas: create/update/delete, every validation rule (title length, zero/negative/`NaN`/`Infinity`/boolean amounts, invalid categories and dates, non-object bodies), list ordering, all filters alone and combined, monthly summary, invalid IDs, and the JSON `404`/`405`/`500` error handlers.

**Browser (user-acceptance) testing:** the dashboard was also exercised end-to-end in Chrome with Playwright, covering 89 user-level checks (add, edit, cancel edit, delete with confirmation, every filter, summary updates, notifications, HTML/script injection safety, persistence after reload, and a 375px mobile layout). All passed both locally (SQLite) and on the live Vercel deployment (Neon PostgreSQL).

## 14. Deployment (Vercel + Neon PostgreSQL)

The app is deployed at **https://spendwise-expense-tracker-chi-seven.vercel.app**.

**How it works**

- Vercel detects the Flask `app` in `app.py` and runs it as a Python serverless function; no `vercel.json` is needed.
- A free **Neon PostgreSQL** database is connected through the project's **Storage** tab, which adds `DATABASE_URL` (and related variables) to the project's environment.
- `database.py` uses PostgreSQL whenever `DATABASE_URL` (or `POSTGRES_URL`) is set, and creates the `expenses` table automatically on first start.
- `.vercelignore` keeps `venv/`, `tests/`, and the local `instance/` database out of the upload.

**First-time setup**

1. Install the Vercel CLI and log in:
   ```bash
   npm install -g vercel
   vercel login
   ```
2. Deploy from the project folder (creates the Vercel project):
   ```bash
   vercel deploy --prod
   ```
3. In the Vercel dashboard, open the project → **Storage** → **Create Database** → **Neon** (Free plan, region `iad1` to match the default function region) → connect it to the project for all environments.
4. Redeploy so the new environment variables take effect:
   ```bash
   vercel deploy --prod
   ```
5. (Optional) Load the sample data into the live database. Because Vercel stores the database credentials as *sensitive* values that cannot be downloaded, the simplest way is to post `seed.py`'s `SAMPLE_EXPENSES` to the live `POST /api/expenses` endpoint, or run `python seed.py` with `DATABASE_URL` set to the Neon connection string from the Neon console.

**Updating the live site**

The project is deployed from the CLI (not connected to GitHub), so pushing to GitHub does **not** redeploy automatically. After changing code, run:

```bash
vercel deploy --prod
```

To redeploy on every push instead, connect the repository with `vercel git connect` or in the project's **Settings → Git**.

## 15. Database Schema

SQLite database file: `instance/expenses.db` (local). In production the same table lives in Neon PostgreSQL, where `id` is `SERIAL PRIMARY KEY` and `amount` is `DOUBLE PRECISION`.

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

## 16. REST API Documentation

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/expenses` | List expenses (optional `category`, `start_date`, `end_date`, `title`) | `200`, `400`, `500` |
| `POST` | `/api/expenses` | Create a new expense | `201`, `400`, `500` |
| `PUT` | `/api/expenses/<id>` | Update an existing expense | `200`, `400`, `404`, `500` |
| `DELETE` | `/api/expenses/<id>` | Delete an existing expense | `200`, `400`, `404`, `500` |
| `GET` | `/api/summary/monthly` | Current month total, count, and category breakdown | `200`, `400`, `500` |

## 17. API Request and Response Examples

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

## 18. Frontend–Backend Communication

- Flask serves `templates/index.html` on `GET /`.
- `static/js/app.js` uses the browser's `fetch()` API to send and receive JSON from `/api/expenses` and `/api/summary/monthly`.
- After every create, update, or delete operation, the frontend refreshes both the filtered expense list and the monthly summary without reloading the page.

## 19. Input Validation

- **Client-side (`app.js`)**: Checks required fields, positive finite amounts, valid categories, and valid `From`/`To` date ranges before sending requests.
- **Server-side (`app.py`)**: Independently validates every field (rejecting empty titles, `0`/negative/`NaN`/`Infinity`/boolean amounts, invalid categories, invalid `YYYY-MM-DD` dates, `start_date > end_date`, and non-integer IDs).
- **Title search (`database.py`)**: The `LIKE` wildcards `%` and `_` (and the escape character `\`) in the search text are escaped, so a search for `50%` matches only titles that literally contain "50%".

## 20. Error Handling

- Centralized Flask `@app.errorhandler` handlers catch `sqlite3.Error`, `404`, `405`, and `500` errors and return clean JSON messages without exposing internal stack traces or database details.
- Frontend `apiRequest()` checks `response.ok` and `payload.success`, displaying clear error banners to the user.

## 21. GitHub Workflow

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

## 22. Completed Features

- Add Expense with validation and instant dashboard refresh
- View All Expenses sorted newest-first with Indian Rupee (`₹`) formatting
- Edit Expense with form pre-population and Cancel Edit
- Delete Expense with confirmation modal and missing-ID handling
- Dynamic Current-Month Summary (total spending, count, category breakdown)
- Multi-criteria backend SQL filtering (Category, From/To Date, Title search, Clear Filters)
- Sample data loader (`seed.py`) for demos
- Automated test suite (71 tests, 99% coverage) plus browser-based user-acceptance testing
- Browser tab icon (favicon)

### Recent Updates

- **Fixed:** the title search treated `%` and `_` as SQL wildcards, so searching `%` returned every expense. These characters are now matched literally.
- **Fixed:** the missing favicon caused a `404` console error on every page load.
- **Added:** `seed.py` sample data, `tests/` suite, and `requirements-dev.txt`.
- **Added:** PostgreSQL support (used automatically when `DATABASE_URL` is set) and deployment to Vercel with a Neon database.

## 23. Skipped Features and Reasons

- **User authentication, charts library, CSV export**: Intentionally omitted to keep the application lightweight, dependency-minimal, and achievable within a 2-hour practical coding assessment.

## 24. Known Limitations

- Single-user application (no login): everyone who opens the live demo sees and can edit the same data.
- Monthly summary displays the current calendar month by default (though `/api/summary/monthly?month=YYYY-MM` supports querying any month via API).
- On Vercel the server clock is UTC, so for the first 5½ hours of a new month in India (00:00–05:30 IST) the live summary still shows the previous month.
- Minor UI issues found during browser testing, not yet fixed:
  - Entering a `From` date later than the `To` date shows an error, but the table keeps showing the previous results.
  - On narrow (phone) screens, the Edit/Delete buttons are off to the right; the table must be scrolled sideways to reach them.
  - Amounts with more than 2 decimal places (e.g. `0.001`) are accepted and stored, but display rounded (`₹0.00`).
  - The delete confirmation dialog does not close with the `Esc` key.
