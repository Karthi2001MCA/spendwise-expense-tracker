"""Load sample (dummy) expenses into SpendWise for demos and manual testing.

Usage:
    python seed.py

Safe to run more than once: an expense is skipped if one with the same
title and date already exists.
"""

import database

SAMPLE_EXPENSES = [
    # (title, amount, category, date, note)
    # --- December 2026 (current month) ---
    ("Morning coffee at Cafe Coffee Day", 180.00, "Food", "2026-12-01", ""),
    ("Ola ride to office", 245.00, "Transport", "2026-12-01", "Peak hour fare"),
    ("Airtel postpaid bill", 599.00, "Bills", "2026-12-01", "December plan"),
    ("Groceries from BigBasket", 1845.50, "Food", "2026-12-01", "Weekly vegetables and staples"),
    ("Movie tickets - PVR", 640.00, "Entertainment", "2026-12-01", "2 tickets"),
    ("Metro card recharge", 500.00, "Transport", "2026-12-01", ""),
    # --- November 2026 ---
    ("House rent", 18000.00, "Bills", "2026-11-01", "November rent"),
    ("Electricity bill (BESCOM)", 1420.00, "Bills", "2026-11-05", ""),
    ("Swiggy dinner order", 465.00, "Food", "2026-11-07", "Biryani"),
    ("Petrol refill", 2000.00, "Transport", "2026-11-09", "Bike"),
    ("Winter jacket - Myntra", 2799.00, "Shopping", "2026-11-12", "Sale purchase"),
    ("Netflix subscription", 649.00, "Entertainment", "2026-11-14", ""),
    ("Lunch with team", 820.00, "Food", "2026-11-18", "Split 4 ways"),
    ("Wireless earbuds", 3499.00, "Shopping", "2026-11-20", "Amazon"),
    ("Pharmacy - medicines", 356.75, "Other", "2026-11-22", ""),
    ("Water purifier service", 750.00, "Other", "2026-11-25", "Annual maintenance"),
    ("Broadband bill (ACT)", 1060.00, "Bills", "2026-11-28", ""),
    # --- October 2026 ---
    ("House rent", 18000.00, "Bills", "2026-10-01", "October rent"),
    ("Diwali sweets", 1250.00, "Food", "2026-10-20", "Haldiram's"),
    ("Diwali gifts", 4200.00, "Shopping", "2026-10-21", "For family"),
    ("Train tickets to hometown", 1580.00, "Transport", "2026-10-18", "IRCTC sleeper"),
    ("Concert entry pass", 1500.00, "Entertainment", "2026-10-26", ""),
    ("Haircut", 300.00, "Other", "2026-10-29", ""),
]


def seed():
    database.init_db()
    existing = {(e["title"], e["date"]) for e in database.get_expenses()}
    added = 0
    for title, amount, category, date, note in SAMPLE_EXPENSES:
        if (title, date) in existing:
            continue
        database.create_expense(title=title, amount=amount, category=category, date=date, note=note)
        added += 1
    print(f"Added {added} sample expense(s); skipped {len(SAMPLE_EXPENSES) - added} already present.")


if __name__ == "__main__":
    seed()
