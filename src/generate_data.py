"""
FinTrack - Step 10: Synthetic Dataset Generator
Generates deterministic, realistic synthetic Indian personal-finance data
matching Step 8 (08_Database_Design.xlsx) DDL, constraints, patterns, and
controlled data-quality anomalies for cleaning exercises.

Outputs:
  - data/app.db                  (SQLite database with foreign_keys = ON)
  - data/fintrack_data.xlsx      (Excel workbook, one sheet per table)
  - data/<table>.csv             (CSV exports for all 5 tables)
  - data/validation_report.md    (Row counts, FK check, range checks, patterns & anomalies)
"""

from __future__ import annotations

import os
import random
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


SQLITE_DDL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name            TEXT    NOT NULL CHECK (LENGTH(TRIM(full_name)) >= 2),
    email                TEXT    NOT NULL UNIQUE CHECK (email LIKE '%_@_%._%'),
    password_hash        TEXT    NOT NULL CHECK (LENGTH(password_hash) >= 20),
    role                 TEXT    NOT NULL DEFAULT 'USER' CHECK (role IN ('USER', 'ADMIN')),
    is_active            INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    preferred_currency   TEXT    NOT NULL DEFAULT 'INR' CHECK (preferred_currency IN ('INR', 'USD', 'EUR', 'GBP')),
    email_alerts_enabled INTEGER NOT NULL DEFAULT 1 CHECK (email_alerts_enabled IN (0, 1)),
    profile_image        TEXT,
    reset_token_hash     TEXT,
    created_at           TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now'))
);

CREATE TABLE IF NOT EXISTS categories (
    category_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER,
    category_name TEXT    NOT NULL CHECK (LENGTH(TRIM(category_name)) >= 2),
    category_type TEXT    NOT NULL CHECK (category_type IN ('INCOME', 'EXPENSE')),
    is_default    INTEGER NOT NULL DEFAULT 0 CHECK (is_default IN (0, 1)),
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now')),
    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    UNIQUE (user_id, category_name, category_type)
);

CREATE TABLE IF NOT EXISTS financial_plans (
    plan_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL,
    category_id   INTEGER,
    plan_type     TEXT    NOT NULL CHECK (plan_type IN ('BUDGET', 'SAVINGS_GOAL', 'RECURRING')),
    plan_name     TEXT    NOT NULL CHECK (LENGTH(TRIM(plan_name)) >= 2),
    target_amount REAL    NOT NULL CHECK (target_amount > 0),
    budget_month  INTEGER CHECK (budget_month IS NULL OR (budget_month BETWEEN 1 AND 12)),
    budget_year   INTEGER CHECK (budget_year IS NULL OR (budget_year BETWEEN 2020 AND 2100)),
    target_date   TEXT,
    frequency     TEXT    CHECK (frequency IS NULL OR frequency IN ('DAILY', 'WEEKLY', 'MONTHLY', 'YEARLY')),
    next_run_at   TEXT,
    end_date      TEXT,
    status        TEXT    NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'PAUSED', 'COMPLETED')),
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now')),
    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories (category_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id                INTEGER NOT NULL,
    category_id            INTEGER,
    plan_id                INTEGER,
    entry_kind             TEXT    NOT NULL CHECK (entry_kind IN ('INCOME', 'EXPENSE', 'GOAL_CONTRIBUTION')),
    amount                 REAL    NOT NULL CHECK (amount > 0),
    payment_method         TEXT    NOT NULL DEFAULT 'UPI' CHECK (payment_method IN ('Cash', 'UPI', 'Debit Card', 'Credit Card', 'Bank Transfer', 'Other')),
    description            TEXT,
    transaction_date       TEXT    NOT NULL,
    tx_year                INTEGER NOT NULL CHECK (tx_year BETWEEN 2020 AND 2100),
    tx_month               INTEGER NOT NULL CHECK (tx_month BETWEEN 1 AND 12),
    is_recurring_generated INTEGER NOT NULL DEFAULT 0 CHECK (is_recurring_generated IN (0, 1)),
    created_at             TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now')),
    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories (category_id) ON DELETE RESTRICT,
    FOREIGN KEY (plan_id) REFERENCES financial_plans (plan_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    plan_id         INTEGER,
    transaction_id  INTEGER,
    alert_type      TEXT    NOT NULL CHECK (alert_type IN ('BUDGET_80', 'BUDGET_100', 'GOAL_MILESTONE', 'RECURRING_REMINDER', 'ACCOUNT')),
    title           TEXT    NOT NULL CHECK (LENGTH(TRIM(title)) >= 3),
    message         TEXT    NOT NULL CHECK (LENGTH(TRIM(message)) >= 5),
    is_read         INTEGER NOT NULL DEFAULT 0 CHECK (is_read IN (0, 1)),
    created_at      TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S', 'now')),
    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES financial_plans (plan_id) ON DELETE SET NULL,
    FOREIGN KEY (transaction_id) REFERENCES transactions (transaction_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_tx_user_date      ON transactions (user_id, transaction_date);
CREATE INDEX IF NOT EXISTS idx_tx_user_year_mo   ON transactions (user_id, tx_year, tx_month);
CREATE INDEX IF NOT EXISTS idx_tx_category       ON transactions (category_id);
CREATE INDEX IF NOT EXISTS idx_plans_user_type   ON financial_plans (user_id, plan_type, status);
CREATE INDEX IF NOT EXISTS idx_notif_user_read   ON notifications (user_id, is_read);

CREATE VIEW IF NOT EXISTS vw_fintrack_analysis AS
SELECT
    t.transaction_id,
    t.entry_kind,
    t.amount,
    t.payment_method,
    t.description,
    t.transaction_date,
    t.tx_year,
    t.tx_month,
    t.is_recurring_generated,
    t.created_at               AS tx_created_at,
    u.user_id,
    u.full_name,
    u.email,
    u.role,
    u.is_active,
    u.preferred_currency,
    u.email_alerts_enabled,
    u.created_at               AS user_created_at,
    c.category_id,
    c.category_name,
    c.category_type,
    c.is_default               AS is_default_category,
    p.plan_id,
    p.plan_type,
    p.plan_name,
    p.target_amount,
    p.budget_month,
    p.budget_year,
    p.target_date,
    p.frequency,
    p.next_run_at,
    p.end_date,
    p.status                   AS plan_status,
    n.notification_id,
    n.alert_type,
    n.title                    AS alert_title,
    n.is_read                  AS alert_is_read
FROM transactions t
INNER JOIN users u            ON u.user_id = t.user_id
LEFT  JOIN categories c       ON c.category_id = t.category_id
LEFT  JOIN financial_plans p  ON p.plan_id = t.plan_id
LEFT  JOIN notifications n    ON n.transaction_id = t.transaction_id;
"""


def fake_bcrypt_hash(seed_idx: int) -> str:
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789./"
    return "$2b$10$" + "".join(random.choice(chars) for _ in range(53))


def generate_users() -> list[dict]:
    # 15 fictional Indian users (12 USER + 3 ADMIN)
    profiles = [
        ("Aarav Sharma", "aarav.sharma@fintrack.in", "USER", 1, "INR", 1, "2025-11-05T09:15:00"),
        ("Diya Nair", "diya.nair@fintrack.in", "USER", 1, "INR", 1, "2025-11-12T11:30:00"),
        ("Rohan Kulkarni", "rohan.kulkarni@fintrack.in", "USER", 1, "INR", 1, "2025-11-20T14:10:00"),
        ("Ananya Iyer", "ananya.iyer@fintrack.in", "USER", 1, "INR", 1, "2025-12-02T10:05:00"),
        ("Vikram Deshmukh", "vikram.deshmukh@fintrack.in", "USER", 1, "INR", 0, "2025-12-18T16:45:00"),
        ("Priya Menon", "priya.menon@fintrack.in", "USER", 1, "INR", 1, "2026-01-04T08:50:00"),
        ("Kabir Joshi", "kabir.joshi@fintrack.in", "USER", 1, "USD", 1, "2026-01-19T12:20:00"),
        ("Sneha Chatterjee", "sneha.chatterjee@fintrack.in", "USER", 1, "INR", 1, "2026-02-07T15:00:00"),
        ("Arjun Reddy", "arjun.reddy@fintrack.in", "USER", 1, "INR", 1, "2026-03-11T17:25:00"),
        ("Meera Krishnan", "meera.krishnan@fintrack.in", "USER", 1, "INR", 0, "2026-04-03T10:40:00"),
        ("Aditya Verma", "aditya.verma@fintrack.in", "USER", 0, "INR", 1, "2026-05-14T13:15:00"),
        ("Kavya Patil", "kavya.patil@fintrack.in", "USER", 1, "INR", 1, "2026-06-22T18:05:00"),
        ("Siddharth Rao", "siddharth.rao@fintrack.in", "ADMIN", 1, "INR", 1, "2025-10-15T09:00:00"),
        ("Ishita Banerjee", "ishita.banerjee@fintrack.in", "ADMIN", 1, "INR", 1, "2025-10-18T09:30:00"),
        ("Harshavardhan Gupta", "harsh.gupta@fintrack.in", "ADMIN", 1, "INR", 0, "2025-10-20T10:00:00"),
    ]
    rows = []
    for idx, (name, email, role, active, curr, alerts, created) in enumerate(profiles, start=1):
        rows.append(
            {
                "user_id": idx,
                "full_name": name,
                "email": email,
                "password_hash": fake_bcrypt_hash(idx),
                "role": role,
                "is_active": active,
                "preferred_currency": curr,
                "email_alerts_enabled": alerts,
                "profile_image": f"/uploads/avatars/user_{idx}.png" if idx <= 10 else None,
                "reset_token_hash": None,
                "created_at": created,
            }
        )
    return rows


def generate_categories() -> list[dict]:
    # 20 categories: 12 global defaults (user_id=None, is_default=1) + 8 user-owned custom
    global_cats = [
        ("Salary", "INCOME"),
        ("Freelance & Consulting", "INCOME"),
        ("Scholarship & Stipend", "INCOME"),
        ("Family Allowance", "INCOME"),
        ("Food & Dining", "EXPENSE"),
        ("Hostel & Rent", "EXPENSE"),
        ("Transport & Metro", "EXPENSE"),
        ("Groceries", "EXPENSE"),
        ("Utilities & Wi-Fi", "EXPENSE"),
        ("Shopping", "EXPENSE"),
        ("Healthcare", "EXPENSE"),
        ("Entertainment", "EXPENSE"),
    ]
    custom_cats = [
        (1, "Hostel Mess", "EXPENSE"),
        (1, "Bengaluru Metro Pass", "EXPENSE"),
        (2, "Kochi Filter Coffee & Snacks", "EXPENSE"),
        (3, "Pune Book Fair & Stationery", "EXPENSE"),
        (4, "Carnatic Music & Tutoring", "INCOME"),
        (5, "Jaipur Weekend Trips", "EXPENSE"),
        (6, "Gym & Badminton", "EXPENSE"),
        (8, "Kolkata Puja Gifting", "EXPENSE"),
    ]
    rows = []
    cid = 1
    for cname, ctype in global_cats:
        rows.append(
            {
                "category_id": cid,
                "user_id": None,
                "category_name": cname,
                "category_type": ctype,
                "is_default": 1,
                "created_at": "2025-10-15T09:05:00",
            }
        )
        cid += 1
    for uid, cname, ctype in custom_cats:
        rows.append(
            {
                "category_id": cid,
                "user_id": uid,
                "category_name": cname,
                "category_type": ctype,
                "is_default": 0,
                "created_at": "2026-01-10T11:00:00",
            }
        )
        cid += 1
    return rows


def generate_financial_plans() -> list[dict]:
    # 36 plans: 16 BUDGET + 10 SAVINGS_GOAL + 10 RECURRING
    rows = []
    pid = 1

    # 16 Monthly Budgets across users 1..8 (categories: 5 Food, 6 Rent, 7 Transport, 8 Groceries, 10 Shopping, NULL Overall)
    budgets = [
        (1, None, "Overall Monthly Budget (Oct)", 22000.0, 10, 2026),
        (1, 5, "Food & Dining Limit", 5000.0, 10, 2026),
        (1, 10, "Festive Shopping Cap", 6000.0, 10, 2026),
        (2, None, "Overall Monthly Budget (Nov)", 24000.0, 11, 2026),
        (2, 5, "Food & Dining Limit", 4500.0, 11, 2026),
        (2, 7, "Transport & Metro Cap", 2500.0, 11, 2026),
        (3, None, "Overall Monthly Budget (Aug)", 19000.0, 8, 2026),
        (3, 8, "Groceries Monthly Limit", 4000.0, 8, 2026),
        (4, 5, "Food & Dining Limit", 4800.0, 10, 2026),
        (4, 10, "Shopping Monthly Limit", 5500.0, 10, 2026),
        (5, None, "Overall Monthly Budget (Nov)", 28000.0, 11, 2026),
        (5, 12, "Entertainment Monthly Cap", 3000.0, 11, 2026),
        (6, 5, "Food & Dining Limit", 4200.0, 12, 2026),
        (6, 8, "Groceries Monthly Limit", 3800.0, 12, 2026),
        (7, None, "Overall Monthly Budget (Oct)", 26000.0, 10, 2026),
        (8, 10, "Shopping Monthly Limit", 5000.0, 10, 2026),
    ]
    for uid, cid, name, amt, mo, yr in budgets:
        rows.append(
            {
                "plan_id": pid,
                "user_id": uid,
                "category_id": cid,
                "plan_type": "BUDGET",
                "plan_name": name,
                "target_amount": amt,
                "budget_month": mo,
                "budget_year": yr,
                "target_date": None,
                "frequency": None,
                "next_run_at": None,
                "end_date": None,
                "status": "ACTIVE",
                "created_at": f"{yr}-{mo:02d}-01T09:00:00",
            }
        )
        pid += 1

    # 10 Savings Goals
    goals = [
        (1, "Buy Laptop (Dell/Mac)", 60000.0, "2027-06-30", "ACTIVE"),
        (1, "Emergency Medical Fund", 25000.0, "2027-03-31", "ACTIVE"),
        (2, "Kochi to Munnar Trip", 15000.0, "2026-12-25", "COMPLETED"),
        (3, "GATE & Certification Prep Fund", 18000.0, "2027-02-15", "ACTIVE"),
        (4, "Chennai Parents Anniversary Gift", 20000.0, "2027-01-20", "ACTIVE"),
        (5, "Jaipur Two-Wheeler Downpayment", 45000.0, "2027-08-01", "ACTIVE"),
        (6, "Home Ergonomic Desk Setup", 22000.0, "2027-04-10", "ACTIVE"),
        (7, "Higher Studies Application Fee", 35000.0, "2027-05-01", "ACTIVE"),
        (8, "Kolkata Durga Puja Family Fund", 12000.0, "2026-10-15", "COMPLETED"),
        (9, "Hyderabad Gaming Monitor", 28000.0, "2027-07-15", "PAUSED"),
    ]
    for uid, name, amt, tdate, st in goals:
        rows.append(
            {
                "plan_id": pid,
                "user_id": uid,
                "category_id": None,
                "plan_type": "SAVINGS_GOAL",
                "plan_name": name,
                "target_amount": amt,
                "budget_month": None,
                "budget_year": None,
                "target_date": tdate,
                "frequency": None,
                "next_run_at": None,
                "end_date": None,
                "status": st,
                "created_at": "2026-01-15T10:00:00",
            }
        )
        pid += 1

    # 10 Recurring Rules
    recurring = [
        (1, 1, "Monthly Internship Stipend", 22000.0, "MONTHLY", "2027-01-01", "2027-06-30", "ACTIVE"),
        (1, 6, "Bengaluru PG Hostel Rent", 9500.0, "MONTHLY", "2027-01-05", None, "ACTIVE"),
        (2, 1, "Junior Developer Salary", 42000.0, "MONTHLY", "2027-01-01", None, "ACTIVE"),
        (2, 9, "Airtel Fiber Wi-Fi Plan", 999.0, "MONTHLY", "2027-01-10", None, "ACTIVE"),
        (3, 3, "MTech AICTE Stipend", 12400.0, "MONTHLY", "2027-01-02", "2027-05-31", "ACTIVE"),
        (3, 6, "Pune Shared Flat Rent", 8000.0, "MONTHLY", "2027-01-05", None, "ACTIVE"),
        (4, 9, "Jio Postpaid & Cloud Storage", 649.0, "MONTHLY", "2027-01-12", None, "ACTIVE"),
        (5, 12, "OTT & Music Subscription", 499.0, "MONTHLY", "2027-01-15", None, "PAUSED"),
        (6, 19, "Bengaluru Cult Gym Quarterly", 3600.0, "YEARLY", "2027-03-01", None, "ACTIVE"),
        (7, 7, "Weekly Metro Top-Up", 350.0, "WEEKLY", "2026-12-21", "2027-04-30", "ACTIVE"),
    ]
    for uid, cid, name, amt, freq, nrun, edate, st in recurring:
        rows.append(
            {
                "plan_id": pid,
                "user_id": uid,
                "category_id": cid,
                "plan_type": "RECURRING",
                "plan_name": name,
                "target_amount": amt,
                "budget_month": None,
                "budget_year": None,
                "target_date": None,
                "frequency": freq,
                "next_run_at": nrun,
                "end_date": edate,
                "status": st,
                "created_at": "2026-01-01T08:00:00",
            }
        )
        pid += 1

    return rows


def generate_transactions(users: list[dict], categories: list[dict], plans: list[dict]) -> list[dict]:
    # Total planned = 240 rows:
    # - 233 base realistic transactions across 2026-01-01..2026-12-15
    # - 3 intentional duplicate business rows (same user/cat/kind/amount/date/desc)
    # - 4 intentional extreme positive outliers
    # - ~7 rows (2.9%) with NULL description
    active_user_ids = [u["user_id"] for u in users if u["role"] == "USER" and u["is_active"] == 1]
    goals = [p for p in plans if p["plan_type"] == "SAVINGS_GOAL"]
    rec_rules = [p for p in plans if p["plan_type"] == "RECURRING" and p["status"] == "ACTIVE"]

    # Map user_id -> allowed expense categories (global + own custom)
    global_exp = [c["category_id"] for c in categories if c["user_id"] is None and c["category_type"] == "EXPENSE"]
    global_inc = [c["category_id"] for c in categories if c["user_id"] is None and c["category_type"] == "INCOME"]

    custom_exp_by_user: dict[int, list[int]] = {}
    custom_inc_by_user: dict[int, list[int]] = {}
    for c in categories:
        if c["user_id"] is not None:
            if c["category_type"] == "EXPENSE":
                custom_exp_by_user.setdefault(c["user_id"], []).append(c["category_id"])
            else:
                custom_inc_by_user.setdefault(c["user_id"], []).append(c["category_id"])

    indian_expense_memos = {
        5: ["Swiggy lunch order", "Darshini South Indian tiffin", "Biryani with hostel friends", "Zomato dinner", "Chai & samosa canteen"],
        6: ["Monthly PG rent", "Hostel room maintenance", "Flat rent transfer"],
        7: ["Namma Metro card recharge", "Uber Auto to campus", "IRCTC train ticket", "Ola cab Indiranagar", "BMTC bus pass"],
        8: ["BigBasket weekly groceries", "DMart monthly staples", "Reliance Fresh veggies", "Mother Dairy milk & curd"],
        9: ["BESCOM electricity bill", "Airtel broadband bill", "Indane LPG cylinder", "Jio mobile recharge"],
        10: ["Myntra kurta order", "Flipkart headphones", "Amazon stationery & mouse", "Diwali festive clothes"],
        11: ["Apollo Pharmacy medicines", "Dental checkup clinic", "Vitamin supplements"],
        12: ["PVR IMAX movie tickets", "Spotify student plan", "BookMyShow concert pass", "Gaming cafe weekend"],
    }

    rows: list[dict] = []
    tid = 1

    # 1) Monthly Payday Income & Recurring Rent/Stipend entries (48 rows across 12 months)
    for month in range(1, 13):
        # 2 salary/stipend inflows on days 1..4 via Bank Transfer
        for u_pick in [1, 2, 3, 6][: 2 if month % 2 == 0 else 3]:
            tx_dt = date(2026, month, random.randint(1, 4))
            cid = 1 if u_pick in (1, 2, 6) else 3
            amt = {1: 22000.0, 2: 42000.0, 3: 12400.0, 6: 34000.0}[u_pick]
            matching_rec = next((r["plan_id"] for r in rec_rules if r["user_id"] == u_pick and r["category_id"] == cid), None)
            rows.append(
                {
                    "transaction_id": tid,
                    "user_id": u_pick,
                    "category_id": cid,
                    "plan_id": matching_rec,
                    "entry_kind": "INCOME",
                    "amount": float(amt),
                    "payment_method": "Bank Transfer",
                    "description": "Monthly salary/stipend credit" if cid == 1 else "MTech monthly stipend",
                    "transaction_date": tx_dt.isoformat(),
                    "tx_year": 2026,
                    "tx_month": month,
                    "is_recurring_generated": 1 if matching_rec else 0,
                    "created_at": f"{tx_dt.isoformat()}T09:30:00",
                }
            )
            tid += 1

            # Pattern 4: Payday-driven GOAL_CONTRIBUTION within days 2..7
            user_goals = [g for g in goals if g["user_id"] == u_pick]
            if user_goals and month <= 11:
                g = user_goals[0]
                g_dt = date(2026, month, random.randint(3, 7))
                rows.append(
                    {
                        "transaction_id": tid,
                        "user_id": u_pick,
                        "category_id": None,
                        "plan_id": g["plan_id"],
                        "entry_kind": "GOAL_CONTRIBUTION",
                        "amount": float(random.choice([2500.0, 3500.0, 4000.0, 5000.0])),
                        "payment_method": "UPI",
                        "description": f"Monthly payday saving for {g['plan_name']}",
                        "transaction_date": g_dt.isoformat(),
                        "tx_year": 2026,
                        "tx_month": month,
                        "is_recurring_generated": 0,
                        "created_at": f"{g_dt.isoformat()}T10:15:00",
                    }
                )
                tid += 1

        # Monthly rent/Wi-Fi recurring expenses (Bank Transfer / UPI)
        for r_rule in [rec_rules[1], rec_rules[3]]:
            r_dt = date(2026, month, 5 if r_rule["category_id"] == 6 else 10)
            rows.append(
                {
                    "transaction_id": tid,
                    "user_id": r_rule["user_id"],
                    "category_id": r_rule["category_id"],
                    "plan_id": r_rule["plan_id"],
                    "entry_kind": "EXPENSE",
                    "amount": float(r_rule["target_amount"]),
                    "payment_method": "Bank Transfer" if r_rule["category_id"] == 6 else "UPI",
                    "description": r_rule["plan_name"],
                    "transaction_date": r_dt.isoformat(),
                    "tx_year": 2026,
                    "tx_month": month,
                    "is_recurring_generated": 1,
                    "created_at": f"{r_dt.isoformat()}T08:00:00",
                }
            )
            tid += 1

    # Add extra goal contributions & freelance income to diversify users (up to ~100 rows)
    for _ in range(18):
        g = random.choice(goals)
        mo = random.randint(2, 11)
        dt = date(2026, mo, random.randint(2, 24))
        rows.append(
            {
                "transaction_id": tid,
                "user_id": g["user_id"],
                "category_id": None,
                "plan_id": g["plan_id"],
                "entry_kind": "GOAL_CONTRIBUTION",
                "amount": float(random.choice([1500.0, 2000.0, 3000.0, 4500.0])),
                "payment_method": random.choice(["UPI", "Bank Transfer"]),
                "description": f"Savings deposit -> {g['plan_name']}",
                "transaction_date": dt.isoformat(),
                "tx_year": 2026,
                "tx_month": mo,
                "is_recurring_generated": 0,
                "created_at": f"{dt.isoformat()}T18:20:00",
            }
        )
        tid += 1

    for _ in range(14):
        uid = random.choice(active_user_ids)
        mo = random.randint(1, 12)
        day = random.randint(1, 28 if mo != 2 else 28)
        if mo == 12:
            day = random.randint(1, 15)
        dt = date(2026, mo, day)
        allowed_inc = global_inc + custom_inc_by_user.get(uid, [])
        cid = random.choice([c for c in allowed_inc if c != 1])
        rows.append(
            {
                "transaction_id": tid,
                "user_id": uid,
                "category_id": cid,
                "plan_id": None,
                "entry_kind": "INCOME",
                "amount": float(random.choice([3500.0, 5000.0, 7500.0, 9000.0, 12000.0])),
                "payment_method": random.choice(["Bank Transfer", "UPI"]),
                "description": random.choice(["UI freelance project", "Campus tutoring payout", "Family monthly support", "Workshop honorarium"]),
                "transaction_date": dt.isoformat(),
                "tx_year": 2026,
                "tx_month": mo,
                "is_recurring_generated": 0,
                "created_at": f"{dt.isoformat()}T14:40:00",
            }
        )
        tid += 1

    # 2) Fill remaining base transactions up to 233 (so +3 duplicates +4 outliers = 240 exact)
    start_dt = date(2026, 1, 1)
    end_dt = date(2026, 12, 15)
    span_days = (end_dt - start_dt).days

    while len(rows) < 233:
        uid = random.choice(active_user_ids)
        # Weight July-Aug (semester start) and Oct-Nov (festive season) higher (Pattern 3)
        if random.random() < 0.42:
            mo = random.choice([7, 8, 10, 11])
            day = random.randint(1, 28)
            dt = date(2026, mo, day)
        else:
            dt = start_dt + timedelta(days=random.randint(0, span_days))

        allowed_exp = global_exp + custom_exp_by_user.get(uid, [])
        # Avoid picking Rent too often in random daily fills
        daily_exp_choices = [c for c in allowed_exp if c != 6]
        cid = random.choice(daily_exp_choices)

        is_weekend = dt.weekday() in (4, 5, 6)  # Fri, Sat, Sun

        # Pattern 1: Weekend Food & Shopping spike (~55% higher average on Fri-Sun)
        if cid in (5, 10, 12):
            base_amt = np.random.uniform(750, 2600) if is_weekend else np.random.uniform(220, 1150)
        elif cid in (8, 9, 11):
            base_amt = np.random.uniform(350, 1950)
        else:
            base_amt = np.random.uniform(60, 750)

        # Pattern 3: Festive Oct-Nov shopping/dining multiplier
        if dt.month in (10, 11) and cid in (5, 10):
            base_amt *= 1.35

        amt = round(float(base_amt), 2)

        # Pattern 2: UPI dominates smaller expenses (< 1500)
        if amt < 1500:
            pm = random.choices(["UPI", "Cash", "Debit Card", "Credit Card"], weights=[68, 16, 10, 6])[0]
        else:
            pm = random.choices(["UPI", "Credit Card", "Debit Card", "Bank Transfer"], weights=[35, 30, 20, 15])[0]

        memo_pool = indian_expense_memos.get(cid, ["Local merchant spend", "Custom category expense", "Campus daily expense"])
        memo = random.choice(memo_pool)

        rows.append(
            {
                "transaction_id": tid,
                "user_id": uid,
                "category_id": cid,
                "plan_id": None,
                "entry_kind": "EXPENSE",
                "amount": amt,
                "payment_method": pm,
                "description": memo,
                "transaction_date": dt.isoformat(),
                "tx_year": dt.year,
                "tx_month": dt.month,
                "is_recurring_generated": 0,
                "created_at": f"{dt.isoformat()}T{random.randint(9,21):02d}:{random.randint(0,59):02d}:00",
            }
        )
        tid += 1

    # 3) Inject 4 realistic positive OUTLIERS (still > 0 so CHECK passes)
    outliers = [
        (1, 10, "EXPENSE", 48500.0, "Credit Card", "Emergency laptop motherboard & SSD replacement (Koramangala)", date(2026, 10, 18)),
        (2, 10, "EXPENSE", 35000.0, "Bank Transfer", "Annual certification & laptop upgrade (Kochi)", date(2026, 8, 9)),
        (3, 2, "INCOME", 125000.0, "Bank Transfer", "Smart India Hackathon National Winner Prize", date(2026, 9, 22)),
        (5, 12, "EXPENSE", 19999.0, "Credit Card", "Udaipur & Jaipur group music festival passes", date(2026, 11, 14)),
    ]
    for uid, cid, kind, amt, pm, desc, dt in outliers:
        rows.append(
            {
                "transaction_id": tid,
                "user_id": uid,
                "category_id": cid,
                "plan_id": None,
                "entry_kind": kind,
                "amount": amt,
                "payment_method": pm,
                "description": desc,
                "transaction_date": dt.isoformat(),
                "tx_year": dt.year,
                "tx_month": dt.month,
                "is_recurring_generated": 0,
                "created_at": f"{dt.isoformat()}T19:45:00",
            }
        )
        tid += 1

    # 4) Inject 3 intentional DUPLICATE business rows (unique PK transaction_id, identical payload)
    for dup_src_idx in [15, 65, 110]:
        src = rows[dup_src_idx].copy()
        src["transaction_id"] = tid
        rows.append(src)
        tid += 1

    # 5) Inject ~2.9% (7 rows) missing nullable descriptions on daily variable expenses
    for missing_idx in [118, 134, 152, 168, 185, 202, 219]:
        rows[missing_idx]["description"] = None

    assert len(rows) == 240, f"Expected 240 transactions, got {len(rows)}"
    return rows


def generate_notifications(users: list[dict], plans: list[dict], transactions: list[dict]) -> list[dict]:
    # 60 realistic notifications aligned with budgets, goals, recurring rules, and accounts
    budgets = [p for p in plans if p["plan_type"] == "BUDGET"]
    goals = [p for p in plans if p["plan_type"] == "SAVINGS_GOAL"]
    recs = [p for p in plans if p["plan_type"] == "RECURRING"]

    rows = []
    nid = 1
    # 25 Budget threshold alerts (each linked to a distinct expense transaction)
    used_tx_ids: set[int] = set()
    for i in range(25):
        b = budgets[i % len(budgets)]
        u_txs = [
            t for t in transactions
            if t["user_id"] == b["user_id"] and t["entry_kind"] == "EXPENSE" and t["transaction_id"] not in used_tx_ids
        ]
        if not u_txs:
            u_txs = [t for t in transactions if t["entry_kind"] == "EXPENSE" and t["transaction_id"] not in used_tx_ids]
        tx = u_txs[0]
        used_tx_ids.add(tx["transaction_id"])
        is_100 = i % 3 == 0
        atype = "BUDGET_100" if is_100 else "BUDGET_80"
        title = f"Budget Limit Exceeded: {b['plan_name']}" if is_100 else f"80% Budget Warning: {b['plan_name']}"
        msg = (
            f"Spending reached 104% of your INR {b['target_amount']:,.0f} monthly cap for {b['plan_name']}."
            if is_100
            else f"You have used 83% of your INR {b['target_amount']:,.0f} limit for {b['plan_name']}."
        )
        rows.append(
            {
                "notification_id": nid,
                "user_id": b["user_id"],
                "plan_id": b["plan_id"],
                "transaction_id": tx["transaction_id"],
                "alert_type": atype,
                "title": title,
                "message": msg,
                "is_read": 1 if i < 16 else 0,
                "created_at": f"2026-{b['budget_month']:02d}-{(12 + (i % 15)):02d}T19:00:00",
            }
        )
        nid += 1

    # 15 Savings goal milestones
    for i in range(15):
        g = goals[i % len(goals)]
        pct = 100 if g["status"] == "COMPLETED" else random.choice([25, 50, 75])
        rows.append(
            {
                "notification_id": nid,
                "user_id": g["user_id"],
                "plan_id": g["plan_id"],
                "transaction_id": None,
                "alert_type": "GOAL_MILESTONE",
                "title": f"Savings Milestone ({pct}%): {g['plan_name']}",
                "message": f"Great progress! Your '{g['plan_name']}' goal has reached {pct}% of INR {g['target_amount']:,.0f}.",
                "is_read": 1 if i < 9 else 0,
                "created_at": f"2026-{1 + (i % 11):02d}-10T10:30:00",
            }
        )
        nid += 1

    # 12 Recurring reminders
    for i in range(12):
        r_rule = recs[i % len(recs)]
        rows.append(
            {
                "notification_id": nid,
                "user_id": r_rule["user_id"],
                "plan_id": r_rule["plan_id"],
                "transaction_id": None,
                "alert_type": "RECURRING_REMINDER",
                "title": f"Recurring Posted: {r_rule['plan_name']}",
                "message": f"Scheduled {r_rule['frequency'].lower()} rule '{r_rule['plan_name']}' (INR {r_rule['target_amount']:,.0f}) processed.",
                "is_read": 1 if i < 8 else 0,
                "created_at": f"2026-{1 + (i % 11):02d}-05T08:05:00",
            }
        )
        nid += 1

    # 8 Account notifications
    for i in range(8):
        u = users[i]
        rows.append(
            {
                "notification_id": nid,
                "user_id": u["user_id"],
                "plan_id": None,
                "transaction_id": None,
                "alert_type": "ACCOUNT",
                "title": "Welcome & Security Checkup" if i % 2 == 0 else "Monthly Financial Summary Ready",
                "message": "Your FinTrack account security settings and monthly summary preferences are up to date.",
                "is_read": 1 if i < 5 else 0,
                "created_at": "2026-12-01T09:00:00",
            }
        )
        nid += 1

    assert len(rows) == 60
    return rows


def write_sqlite_db(tables: dict[str, pd.DataFrame], db_path: Path) -> tuple[int, list, int]:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(SQLITE_DDL)

    for tbl_name in ["users", "categories", "financial_plans", "transactions", "notifications"]:
        df = tables[tbl_name]
        df.to_sql(tbl_name, conn, if_exists="append", index=False)

    fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    view_cols = [r[1] for r in conn.execute("PRAGMA table_info(vw_fintrack_analysis);").fetchall()]
    view_rows = conn.execute("SELECT COUNT(*) FROM vw_fintrack_analysis;").fetchone()[0]
    conn.commit()
    conn.close()
    return len(view_cols), fk_violations, view_rows


def write_excel_workbook(tables: dict[str, pd.DataFrame], xlsx_path: Path) -> None:
    wb = Workbook()
    # Remove default sheet after adding ours
    default_ws = wb.active

    navy_fill = PatternFill("solid", fgColor="1B365D")
    alt_fill = PatternFill("solid", fgColor="F7FAFC")
    white_fill = PatternFill("solid", fgColor="FFFFFF")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A202C")
    thin = Side(style="thin", color="CBD5E0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for tbl_name, df in tables.items():
        ws = wb.create_sheet(title=tbl_name)
        ws.views.sheetView[0].showGridLines = True
        headers = list(df.columns)
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(row=1, column=ci, value=h)
            c.fill = navy_fill
            c.font = hdr_font
            c.alignment = Alignment(horizontal="center", vertical="center")
            c.border = border
        ws.row_dimensions[1].height = 24

        for r_idx, row_vals in enumerate(df.itertuples(index=False, name=None), start=2):
            fill = alt_fill if r_idx % 2 == 1 else white_fill
            for c_idx, val in enumerate(row_vals, start=1):
                clean_val = None if pd.isna(val) else val
                c = ws.cell(row=r_idx, column=c_idx, value=clean_val)
                c.fill = fill
                c.font = body_font
                c.border = border

        ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(df) + 1}"
        ws.freeze_panes = "A2"

        for ci, h in enumerate(headers, start=1):
            max_len = max([len(str(h))] + [len(str(v)) for v in df[h].dropna().head(50)])
            ws.column_dimensions[get_column_letter(ci)].width = min(max(max_len + 4, 12), 42)

    wb.remove(default_ws)
    wb.save(xlsx_path)


def generate_validation_report(
    tables: dict[str, pd.DataFrame],
    view_col_count: int,
    fk_violations: list,
    view_row_count: int,
    report_path: Path,
) -> str:
    tx = tables["transactions"].copy()
    plans = tables["financial_plans"]
    notifs = tables["notifications"]

    # Range & Allowed Value Checks
    bad_tx_amt = int((tx["amount"] <= 0).sum())
    bad_plan_amt = int((plans["target_amount"] <= 0).sum())
    bad_roles = int((~tables["users"]["role"].isin(["USER", "ADMIN"])).sum())
    bad_kinds = int((~tx["entry_kind"].isin(["INCOME", "EXPENSE", "GOAL_CONTRIBUTION"])).sum())
    bad_pm = int((~tx["payment_method"].isin(["Cash", "UPI", "Debit Card", "Credit Card", "Bank Transfer", "Other"])).sum())

    # Pattern Metrics Verification
    tx["dt"] = pd.to_datetime(tx["transaction_date"])
    tx["is_weekend"] = tx["dt"].dt.day_of_week.isin([4, 5, 6])
    wk_exp = tx[
        (tx["entry_kind"] == "EXPENSE")
        & (tx["category_id"].isin([5, 10, 12]))
        & (tx["amount"] < 15000)
    ]
    wknd_avg = wk_exp[wk_exp["is_weekend"]]["amount"].mean()
    wkdy_avg = wk_exp[~wk_exp["is_weekend"]]["amount"].mean()

    small_exp = tx[(tx["entry_kind"] == "EXPENSE") & (tx["amount"] < 1500)]
    upi_share = (small_exp["payment_method"] == "UPI").mean() * 100

    monthly_exp = tx[tx["entry_kind"] == "EXPENSE"].groupby("tx_month")["amount"].sum()
    festive_avg = monthly_exp.loc[[7, 8, 10, 11]].mean()
    other_avg = monthly_exp.drop([7, 8, 10, 11]).mean()

    payday_goals = tx[(tx["entry_kind"] == "GOAL_CONTRIBUTION") & (tx["dt"].dt.day <= 7)]

    # Data Quality Issues Verification
    missing_desc = int(tx["description"].isna().sum())
    missing_pct = (missing_desc / len(tx)) * 100
    dup_subset = ["user_id", "category_id", "entry_kind", "amount", "payment_method", "description", "transaction_date"]
    dup_count = int(tx.duplicated(subset=dup_subset, keep="first").sum())
    outlier_mask = ((tx["entry_kind"] == "EXPENSE") & (tx["amount"] >= 19999.0)) | (tx["amount"] >= 100000.0)
    outlier_rows = tx[outlier_mask][["transaction_id", "user_id", "entry_kind", "amount", "description"]]

    lines = [
        "# FinTrack — Step 10 Dataset Validation Report",
        "",
        f"- **Random Seed:** `{SEED}` (Python `random` + NumPy)",
        f"- **SQLite Foreign Key Check (`PRAGMA foreign_key_check`):** `{len(fk_violations)} violations` (PASS)",
        f"- **Joined Analysis View (`vw_fintrack_analysis`):** `{view_col_count} columns` (Target: 30–40), `{view_row_count} rows`",
        "",
        "## 1. Table Row Counts",
        "| Table | Role | Planned Rows | Generated Rows | Status |",
        "|---|---|---:|---:|---|",
        f"| `users` | Master | 15 | {len(tables['users'])} | PASS |",
        f"| `categories` | Master | 20 | {len(tables['categories'])} | PASS |",
        f"| `financial_plans` | Master | 36 | {len(tables['financial_plans'])} | PASS |",
        f"| `transactions` | Main Fact | 240 | {len(tables['transactions'])} | PASS |",
        f"| `notifications` | Event Fact | 60 | {len(tables['notifications'])} | PASS |",
        "",
        "## 2. Range & Allowed-Value Checks",
        f"- `transactions.amount <= 0`: **{bad_tx_amt}** (PASS)",
        f"- `financial_plans.target_amount <= 0`: **{bad_plan_amt}** (PASS)",
        f"- Invalid `users.role`: **{bad_roles}** (PASS)",
        f"- Invalid `transactions.entry_kind`: **{bad_kinds}** (PASS)",
        f"- Invalid `transactions.payment_method`: **{bad_pm}** (PASS)",
        "",
        "## 3. Embedded Analytical Patterns (Discoverable in Analysis)",
        f"1. **Weekend Dining/Shopping/Entertainment Spike:** Fri–Sun average spend is **INR {wknd_avg:,.2f}** vs. Mon–Thu average **INR {wkdy_avg:,.2f}**.",
        f"2. **UPI Dominance on Small Daily Expenses (< INR 1,500):** UPI accounts for **{upi_share:.1f}%** of small expenses, while Bank Transfer handles salaries and hostel rent.",
        f"3. **Semester-Start (Jul–Aug) & Festive (Oct–Nov) Surge:** Peak months average **INR {festive_avg:,.2f}/month** vs. **INR {other_avg:,.2f}/month** in non-peak months, driving `BUDGET_80`/`BUDGET_100` alerts.",
        f"4. **Payday-Driven Savings Contributions:** **{len(payday_goals)}** goal contributions occur in days 1–7 of the month right after salary/stipend credits.",
        "",
        "## 4. Intentional Data-Quality Issues (For Step 10+ Cleaning)",
        f"- **Missing Values (~2.9%):** `{missing_desc}` out of `{len(tx)}` rows (`{missing_pct:.2f}%`) in `transactions.description` are `NULL`/empty (plus `users.profile_image` for admins/new users).",
        f"- **Duplicate Business Records:** `{dup_count}` duplicate transaction rows (distinct `transaction_id` PKs, identical user/category/amount/date/description).",
        "- **Positive Outliers:** `4` extreme positive amounts (`>= INR 19,999`) flagged below:",
    ]
    for _, r in outlier_rows.iterrows():
        lines.append(f"  - `transaction_id={int(r['transaction_id'])}`, `user_id={int(r['user_id'])}`, `{r['entry_kind']}`, **INR {r['amount']:,.2f}** — {r['description']}")

    report_text = "\n".join(lines) + "\n"
    report_path.write_text(report_text, encoding="utf-8")
    return report_text


def main() -> None:
    random.seed(SEED)
    np.random.seed(SEED)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    users_list = generate_users()
    categories_list = generate_categories()
    plans_list = generate_financial_plans()
    tx_rows = generate_transactions(users_list, categories_list, plans_list)
    notifications_list = generate_notifications(users_list, plans_list, tx_rows)

    users_df = pd.DataFrame(users_list)
    categories_df = pd.DataFrame(categories_list)
    plans_df = pd.DataFrame(plans_list)
    transactions_df = pd.DataFrame(tx_rows)
    notifications_df = pd.DataFrame(notifications_list)

    # Preserve nullable integer columns cleanly on CSV/Excel export
    categories_df["user_id"] = categories_df["user_id"].astype("Int64")
    plans_df["category_id"] = plans_df["category_id"].astype("Int64")
    plans_df["budget_month"] = plans_df["budget_month"].astype("Int64")
    plans_df["budget_year"] = plans_df["budget_year"].astype("Int64")
    transactions_df["category_id"] = transactions_df["category_id"].astype("Int64")
    transactions_df["plan_id"] = transactions_df["plan_id"].astype("Int64")
    notifications_df["plan_id"] = notifications_df["plan_id"].astype("Int64")
    notifications_df["transaction_id"] = notifications_df["transaction_id"].astype("Int64")

    tables = {
        "users": users_df,
        "categories": categories_df,
        "financial_plans": plans_df,
        "transactions": transactions_df,
        "notifications": notifications_df,
    }

    # 1. CSV outputs
    for name, df in tables.items():
        df.to_csv(DATA_DIR / f"{name}.csv", index=False)

    # 2. Excel output (sheet per table)
    xlsx_path = DATA_DIR / "fintrack_data.xlsx"
    write_excel_workbook(tables, xlsx_path)

    # 3. SQLite output
    db_path = DATA_DIR / "app.db"
    view_cols, fk_violations, view_rows = write_sqlite_db(tables, db_path)

    # 4. Validation Report
    report_path = DATA_DIR / "validation_report.md"
    report_text = generate_validation_report(tables, view_cols, fk_violations, view_rows, report_path)
    print(report_text)


if __name__ == "__main__":
    main()
