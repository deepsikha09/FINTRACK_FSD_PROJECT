"""
FinTrack - Step 13: Analytical & Statistical Technical Tests (TC-T-07 to TC-T-13)
Tests KPI formulas on tiny deterministic fixtures and SciPy statistics functions
against src.analysis (implemented in Step 15).
"""

from __future__ import annotations

from pathlib import Path
import sqlite3

import pandas as pd
import pytest


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "app.db"


@pytest.fixture
def tiny_tx_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"transaction_id": 1, "user_id": 1, "category_id": 1, "category_name": "Salary", "plan_id": None, "entry_kind": "INCOME", "amount": 10000.0, "payment_method": "Bank Transfer", "transaction_date": "2026-10-01", "tx_year": 2026, "tx_month": 10},
            {"transaction_id": 2, "user_id": 1, "category_id": 5, "category_name": "Food & Dining", "plan_id": None, "entry_kind": "EXPENSE", "amount": 3000.0, "payment_method": "UPI", "transaction_date": "2026-10-05", "tx_year": 2026, "tx_month": 10},
            {"transaction_id": 3, "user_id": 1, "category_id": 5, "category_name": "Food & Dining", "plan_id": None, "entry_kind": "EXPENSE", "amount": 1200.0, "payment_method": "UPI", "transaction_date": "2026-10-12", "tx_year": 2026, "tx_month": 10},
            {"transaction_id": 4, "user_id": 1, "category_id": 7, "category_name": "Transport & Metro", "plan_id": None, "entry_kind": "EXPENSE", "amount": 800.0, "payment_method": "Cash", "transaction_date": "2026-10-15", "tx_year": 2026, "tx_month": 10},
            {"transaction_id": 5, "user_id": 1, "category_id": None, "category_name": None, "plan_id": 20, "entry_kind": "GOAL_CONTRIBUTION", "amount": 2000.0, "payment_method": "UPI", "transaction_date": "2026-10-03", "tx_year": 2026, "tx_month": 10},
        ]
    )


@pytest.fixture
def tiny_plans_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"plan_id": 10, "user_id": 1, "category_id": 5, "plan_type": "BUDGET", "plan_name": "Food Limit", "target_amount": 5000.0, "budget_month": 10, "budget_year": 2026, "status": "ACTIVE"},
            {"plan_id": 11, "user_id": 1, "category_id": None, "plan_type": "BUDGET", "plan_name": "Overall Oct", "target_amount": 4500.0, "budget_month": 10, "budget_year": 2026, "status": "ACTIVE"},
            {"plan_id": 20, "user_id": 1, "category_id": None, "plan_type": "SAVINGS_GOAL", "plan_name": "Buy Laptop", "target_amount": 10000.0, "budget_month": None, "budget_year": None, "status": "ACTIVE"},
        ]
    )


def test_tc_t_07_compute_kpis_tiny_dataset(tiny_tx_df):
    """TC-T-07: Verify exact KPI arithmetic on a known 5-row dataset."""
    from src.analysis import compute_kpis

    kpis = compute_kpis(tiny_tx_df)
    assert kpis["total_income"] == pytest.approx(10000.0)
    assert kpis["total_expenses"] == pytest.approx(5000.0)
    assert kpis["available_balance"] == pytest.approx(5000.0)
    assert kpis["total_savings"] == pytest.approx(2000.0)


def test_tc_t_08_category_breakdown_and_top_category(tiny_tx_df):
    """TC-T-08: Verify category totals, share %, and #1 top category."""
    from src.analysis import compute_category_breakdown

    cat_df = compute_category_breakdown(tiny_tx_df)
    assert cat_df.iloc[0]["category_name"] == "Food & Dining"
    assert cat_df.iloc[0]["spent"] == pytest.approx(4200.0)
    assert cat_df.iloc[0]["share_pct"] == pytest.approx(84.0)
    assert cat_df["spent"].sum() == pytest.approx(5000.0)


def test_tc_t_09_budget_utilization_and_thresholds(tiny_tx_df, tiny_plans_df):
    """TC-T-09: Verify 80% warning and 100% exceeded budget utilization calculations."""
    from src.analysis import compute_budget_utilization

    b_df = compute_budget_utilization(tiny_tx_df, tiny_plans_df)
    food_row = b_df[b_df["plan_name"] == "Food Limit"].iloc[0]
    overall_row = b_df[b_df["plan_name"] == "Overall Oct"].iloc[0]

    assert food_row["spent"] == pytest.approx(4200.0)
    assert food_row["remaining"] == pytest.approx(800.0)
    assert food_row["utilization_pct"] == pytest.approx(84.0)
    assert food_row["alert_level"] == "WARNING_80"

    assert overall_row["spent"] == pytest.approx(5000.0)
    assert overall_row["utilization_pct"] == pytest.approx(111.11, abs=0.05)
    assert overall_row["alert_level"] == "EXCEEDED_100"


def test_tc_t_10_savings_goal_progress(tiny_tx_df, tiny_plans_df):
    """TC-T-10: Verify savings goal accumulated total and completion percentage."""
    from src.analysis import compute_goal_progress

    g_df = compute_goal_progress(tiny_tx_df, tiny_plans_df)
    laptop = g_df[g_df["plan_name"] == "Buy Laptop"].iloc[0]
    assert laptop["accumulated"] == pytest.approx(2000.0)
    assert laptop["completion_pct"] == pytest.approx(20.0)


def test_tc_t_11_payment_mix_and_monthly_trends(tiny_tx_df):
    """TC-T-11: Verify payment method mix and monthly cashflow trend computation."""
    from src.analysis import compute_monthly_trends, compute_payment_mix

    pm_df = compute_payment_mix(tiny_tx_df)
    upi = pm_df[pm_df["payment_method"] == "UPI"].iloc[0]
    assert upi["spent"] == pytest.approx(4200.0)

    trend_df = compute_monthly_trends(tiny_tx_df)
    oct_row = trend_df[(trend_df["tx_year"] == 2026) & (trend_df["tx_month"] == 10)].iloc[0]
    assert oct_row["income"] == pytest.approx(10000.0)
    assert oct_row["expense"] == pytest.approx(5000.0)
    assert oct_row["net_cashflow"] == pytest.approx(5000.0)


def test_tc_t_12_weekend_vs_weekday_statistics():
    """TC-T-12: Verify SciPy hypothesis test detects weekend Dining/Shopping spend spike."""
    from src.analysis import weekend_vs_weekday_stats

    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM vw_fintrack_analysis;", conn)
    conn.close()

    stats_res = weekend_vs_weekday_stats(df)
    assert stats_res["weekend_mean"] > stats_res["weekday_mean"]
    assert 0.0 <= stats_res["p_value"] < 0.05


def test_tc_t_13_outlier_detection():
    """TC-T-13: Verify IQR/statistical detector flags the 4 synthetic extreme positive outliers."""
    from src.analysis import detect_amount_outliers

    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM transactions;", conn)
    conn.close()

    outliers = detect_amount_outliers(df)
    flagged_ids = set(outliers["transaction_id"].tolist())
    assert {234, 235, 236, 237}.issubset(flagged_ids)
