"""
FinTrack - Step 13: Data & Integrity Technical Tests (TC-T-01 to TC-T-06)
Covers SQLite data/app.db loading, row/column counts, unique PKs, valid FKs,
CHECK constraints, and cleaning pipeline checks (src.data_loader).
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import pytest


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "app.db"


@pytest.fixture(scope="module")
def db_conn():
    assert DB_PATH.exists(), f"Database missing at {DB_PATH}. Run src/generate_data.py first."
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    yield conn
    conn.close()


def test_tc_t_01_db_loads_all_tables_and_view(db_conn):
    """TC-T-01: Verify data/app.db contains all 5 tables and vw_fintrack_analysis."""
    rows = db_conn.execute(
        "SELECT name, type FROM sqlite_master WHERE type IN ('table', 'view');"
    ).fetchall()
    objects = {name: obj_type for name, obj_type in rows}

    for tbl in ["users", "categories", "financial_plans", "transactions", "notifications"]:
        assert objects.get(tbl) == "table", f"Missing table: {tbl}"
    assert objects.get("vw_fintrack_analysis") == "view", "Missing vw_fintrack_analysis view"


def test_tc_t_02_row_and_column_counts(db_conn):
    """TC-T-02: Verify expected row counts and 37-column joined view."""
    expected_counts = {
        "users": (15, 11),
        "categories": (20, 6),
        "financial_plans": (36, 14),
        "transactions": (240, 13),
        "notifications": (60, 9),
    }
    for tbl, (exp_rows, exp_cols) in expected_counts.items():
        row_cnt = db_conn.execute(f"SELECT COUNT(*) FROM {tbl};").fetchone()[0]
        col_cnt = len(db_conn.execute(f"PRAGMA table_info({tbl});").fetchall())
        assert row_cnt == exp_rows, f"{tbl}: expected {exp_rows} rows, got {row_cnt}"
        assert col_cnt == exp_cols, f"{tbl}: expected {exp_cols} cols, got {col_cnt}"

    view_cols = db_conn.execute("PRAGMA table_info(vw_fintrack_analysis);").fetchall()
    assert 30 <= len(view_cols) <= 40, f"Joined view has {len(view_cols)} cols (expected 30-40)"
    assert len(view_cols) == 37


def test_tc_t_03_unique_primary_keys(db_conn):
    """TC-T-03: Verify all primary keys are non-null and strictly unique."""
    pk_map = {
        "users": "user_id",
        "categories": "category_id",
        "financial_plans": "plan_id",
        "transactions": "transaction_id",
        "notifications": "notification_id",
    }
    for tbl, pk in pk_map.items():
        df = pd.read_sql_query(f"SELECT {pk} FROM {tbl};", db_conn)
        assert df[pk].isna().sum() == 0
        assert df[pk].is_unique, f"Duplicate PKs found in {tbl}.{pk}"


def test_tc_t_04_valid_foreign_keys(db_conn):
    """TC-T-04: Verify PRAGMA foreign_key_check returns zero violations."""
    violations = db_conn.execute("PRAGMA foreign_key_check;").fetchall()
    assert violations == [], f"Foreign key violations detected: {violations}"


def test_tc_t_05_check_constraints_reject_invalid_values(db_conn):
    """TC-T-05: Verify SQLite CHECK constraints block negative amounts and invalid enums."""
    with pytest.raises(sqlite3.IntegrityError):
        db_conn.execute(
            """
            INSERT INTO transactions
                (user_id, category_id, entry_kind, amount, payment_method, transaction_date, tx_year, tx_month)
            VALUES (1, 5, 'EXPENSE', -100.0, 'UPI', '2026-12-01', 2026, 12);
            """
        )
    db_conn.rollback()

    with pytest.raises(sqlite3.IntegrityError):
        db_conn.execute(
            """
            INSERT INTO users (full_name, email, password_hash, role)
            VALUES ('Test User', 'invalid_role@fintrack.in', 'hash_len_greater_than_20_chars', 'SUPERUSER');
            """
        )
    db_conn.rollback()


def test_tc_t_06_data_loader_and_cleaning():
    """TC-T-06: Verify src.data_loader loads and cleans duplicates, missing descriptions, and flags outliers."""
    from src.data_loader import clean_transactions, load_analysis_view

    raw_df = load_analysis_view(DB_PATH)
    assert len(raw_df) == 240
    assert raw_df.shape[1] == 37

    cleaned_df, quality_summary = clean_transactions(raw_df)
    assert quality_summary["duplicates_removed"] == 3
    assert quality_summary["missing_descriptions_filled"] == 7
    assert quality_summary["outliers_flagged"] >= 4
    assert len(cleaned_df) == 237
    assert cleaned_df["description"].isna().sum() == 0
