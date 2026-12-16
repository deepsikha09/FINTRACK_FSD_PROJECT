"""
FinTrack - Step 13: Streamlit AppTest Integration & Performance Tests (TC-T-14 to TC-T-16)
Verifies app.py starts cleanly, all 8 multipage screens render with zero exceptions,
and initial load completes in under 3.0 seconds.
"""

from __future__ import annotations

import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


BASE_DIR = Path(__file__).resolve().parent.parent
APP_FILE = BASE_DIR / "app.py"
PAGES_DIR = BASE_DIR / "pages"

EXPECTED_PAGES = [
    "01_Overview_KPIs.py",
    "02_Trend.py",
    "03_Compare.py",
    "04_EDA_Statistics.py",
    "05_Insights.py",
    "06_Data_Download.py",
    "07_Data_Quality.py",
    "08_About.py",
]


def test_tc_t_14_app_starts_without_exceptions():
    """TC-T-14: Verify main app.py starts cleanly via Streamlit AppTest."""
    assert APP_FILE.exists(), f"Missing entrypoint {APP_FILE}"
    at = AppTest.from_file(str(APP_FILE), default_timeout=10)
    at.run()
    assert not at.exception, f"app.py raised exception: {at.exception}"


@pytest.mark.parametrize("page_name", EXPECTED_PAGES)
def test_tc_t_15_every_page_renders(page_name: str):
    """TC-T-15: Verify each of the 8 multipage screens renders without exceptions."""
    page_path = PAGES_DIR / page_name
    assert page_path.exists(), f"Missing page file: {page_path}"
    at = AppTest.from_file(str(page_path), default_timeout=10)
    at.run()
    assert not at.exception, f"{page_name} raised exception: {at.exception}"


def test_tc_t_16_initial_load_under_3_seconds():
    """TC-T-16: Verify cold app.py + DB load finishes in under 3.0 seconds."""
    assert APP_FILE.exists(), f"Missing entrypoint {APP_FILE}"
    t0 = time.perf_counter()
    at = AppTest.from_file(str(APP_FILE), default_timeout=10)
    at.run()
    elapsed = time.perf_counter() - t0
    assert not at.exception
    assert elapsed < 3.0, f"App load took {elapsed:.2f}s (expected < 3.0s)"
