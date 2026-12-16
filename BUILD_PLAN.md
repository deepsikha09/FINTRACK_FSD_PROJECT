# FinTrack – Personal Finance & Expense Tracker | Build Plan

> **Master Execution Input for Step 15:** Follow `BUILD-01` through `BUILD-15` strictly in order, verifying each task's check and passing tests before starting the next task.

---

## 1. Project Summary

FinTrack is a full-stack personal finance and expense analytics web application built to help college students and everyday earners manage cashflow in one unified workspace.
It replaces fragmented spreadsheets with a 5-table relational SQLite database (`data/app.db`: 3 master tables `users`, `categories`, `financial_plans` + 2 fact tables `transactions`, `notifications`) and a 37-column joined analytical view (`vw_fintrack_analysis`).
Users can track income, expenses across payment methods (`UPI`, `Cash`, `Debit/Credit Card`, `Bank Transfer`), monthly category/overall budgets with proactive 80% and 100% threshold alerts, savings goals, and recurring schedules.
All 10 Operational Questions (`OQ-01`–`OQ-10`), 16 Business Requirements (`BR-01`–`BR-16`), and 18 User Stories (`US-01`–`US-18`) are traced end-to-end in the Requirements Traceability Matrix (`docs/04_Traceability_Matrix.xlsx`).
A deterministic synthetic Indian dataset (`SEED = 42`, 240 transactions + 131 master/notification rows) embeds 4 realistic behavioral patterns and controlled anomalies for data-quality auditing.
The multipage Streamlit interface (`app.py` + 8 pages `UI-01`–`UI-08`) uses `st.iframe` with the Tailwind CSS CDN, shared `st.session_state` sidebar filters, Plotly interactive charts, and SciPy/statsmodels statistical testing.
Filtered transactions and financial summaries export cleanly to CSV, formatted Excel (`.xlsx`), and PDF reports (`fpdf2`).
Role-separated Admin governance (`ADMIN` vs `USER`) surfaces aggregate platform adoption and transaction volume without leaking private user ledgers.
A 23-test `pytest` + `Streamlit AppTest` suite (`tests/test_data.py`, `tests/test_analysis.py`, `tests/test_app.py`) verifies data integrity, analytical formulas, and `< 3.0s` UI rendering.
The final application is documented in `README.md` and prepared for GitHub + Streamlit Community Cloud deployment.

### Project Document Links
- **Step 1 — Project Understanding:** [docs/01_FinTrack_Project_Understanding.docx](docs/01_FinTrack_Project_Understanding.docx)
- **Step 2 — How Might We Statements:** [docs/02_HMW_Statements.docx](docs/02_HMW_Statements.docx)
- **Step 3 — Needs Analysis:** [docs/03_Needs_Analysis.docx](docs/03_Needs_Analysis.docx)
- **Step 4/8/11/12/13 — Final Requirements Traceability Matrix (RTM):** [docs/04_Traceability_Matrix.xlsx](docs/04_Traceability_Matrix.xlsx)
- **Step 5 — Business Requirements Document (BRD):** [docs/05_BRD.docx](docs/05_BRD.docx)
- **Step 8 — Database Design & SQLite DDL:** [docs/08_Database_Design.xlsx](docs/08_Database_Design.xlsx)
- **Step 9 — Entity Relationship Diagram (Word + PNG):** [docs/09_ER_Diagram.docx](docs/09_ER_Diagram.docx) | [docs/09_ER_Diagram.png](docs/09_ER_Diagram.png)
- **Step 10 — Dataset Generator, DB, Workbook & Validation Report:** [src/generate_data.py](src/generate_data.py) | [data/app.db](data/app.db) | [data/fintrack_data.xlsx](data/fintrack_data.xlsx) | [data/validation_report.md](data/validation_report.md)
- **Step 11 — User Stories & Sprint Plan:** [docs/11_User_Stories.docx](docs/11_User_Stories.docx)
- **Step 12 — UI Framework, Theme & Starter UI:** [docs/12_UI_Framework.docx](docs/12_UI_Framework.docx) | [.streamlit/config.toml](.streamlit/config.toml) | [src/ui.py](src/ui.py)
- **Step 13 — Test Cases & Pytest Suite:** [docs/13_Test_Cases.docx](docs/13_Test_Cases.docx) | [tests/test_data.py](tests/test_data.py) | [tests/test_analysis.py](tests/test_analysis.py) | [tests/test_app.py](tests/test_app.py)
- **Step 14 — Build Plan (This Document):** [BUILD_PLAN.md](BUILD_PLAN.md) | [docs/14_BUILD_PLAN.docx](docs/14_BUILD_PLAN.docx)

---

## 2. Final Folder Structure

```text
FINTRACK/
├── .streamlit/
│   └── config.toml                 # 4-color FinTrack Streamlit theme
├── data/
│   ├── app.db                      # SQLite database (5 tables + vw_fintrack_analysis)
│   ├── fintrack_data.xlsx          # Excel export (sheet per table)
│   ├── users.csv                   # 15 synthetic Indian users
│   ├── categories.csv              # 20 categories (12 global + 8 custom)
│   ├── financial_plans.csv         # 36 plans (16 budgets, 10 goals, 10 recurring)
│   ├── transactions.csv            # 240 transactions (income, expense, goal contribs)
│   ├── notifications.csv           # 60 alerts & milestones
│   └── validation_report.md        # Step 10 row, FK, range & anomaly checks
├── docs/
│   ├── 01_FinTrack_Project_Understanding.docx
│   ├── 02_HMW_Statements.docx
│   ├── 03_Needs_Analysis.docx
│   ├── 04_Traceability_Matrix.xlsx
│   ├── 05_BRD.docx
│   ├── 08_Database_Design.xlsx
│   ├── 09_ER_Diagram.docx
│   ├── 09_ER_Diagram.png
│   ├── 11_User_Stories.docx
│   ├── 12_UI_Framework.docx
│   ├── 13_Test_Cases.docx
│   └── 14_BUILD_PLAN.docx
├── pages/
│   ├── 01_Overview_KPIs.py         # UI-01: KPIs, Income vs Expense, Donut, Alerts
│   ├── 02_Trend.py                 # UI-02: Monthly trends, net cashflow, recurring
│   ├── 03_Compare.py               # UI-03: Category vs Budget, Payment Mix, MoM
│   ├── 04_EDA_Statistics.py        # UI-04: Box plots, histograms, SciPy tests
│   ├── 05_Insights.py              # UI-05: Budgets 80/100%, Goals, Notifications
│   ├── 06_Data_Download.py         # UI-06: CRUD, search/pagination, PDF/Excel/CSV
│   ├── 07_Data_Quality.py          # UI-07: Data audit & Admin governance
│   └── 08_About.py                 # UI-08: Profile, preferences, reset & OQ guide
├── src/
│   ├── __init__.py
│   ├── generate_data.py            # Step 10 deterministic data generator
│   ├── data_loader.py              # Step 15 SQLite loader, st.cache_data, CRUD & cleaner
│   ├── analysis.py                 # Step 15 KPI, budget, goal, SciPy & export helpers
│   └── ui.py                       # Step 12/15 Tailwind CDN + st.iframe components
├── tests/
│   ├── test_data.py                # TC-T-01..06
│   ├── test_analysis.py            # TC-T-07..13
│   └── test_app.py                 # TC-T-14..16
├── app.py                          # Main Streamlit multipage entrypoint
├── BUILD_PLAN.md                   # Master step-by-step AI build plan
├── README.md                       # Project setup, usage & deployment guide
└── requirements.txt                # Pinned Python dependencies
```

---

## 3. Step-by-Step Build Tasks (`BUILD-01` to `BUILD-15`)

### BUILD-01 — Project Setup & Pinned `requirements.txt`
- **Goal:** Create `requirements.txt` with pinned versions, add `src/__init__.py`, and confirm `.streamlit/config.toml` and `data/app.db` are ready.
- **Files:** `requirements.txt`, `src/__init__.py`, `.streamlit/config.toml`
- **User Stories + Feature IDs:** Foundation (`F-01`–`F-10`, `US-01`–`US-18`)
- **Exact Prompt for the AI:**
  > Create `requirements.txt` pinned to our verified environment (`streamlit==1.67.0`, `pandas==3.1.1`, `numpy==2.5.5`, `scipy==1.18.1`, `statsmodels==0.15.0`, `plotly==7.1.0`, `openpyxl==3.1.5`, `fpdf2==2.9.0`, `pytest==9.2.0`, `python-docx==1.2.0`, `pillow==13.0.0`) and create an empty `src/__init__.py`. Verify `.streamlit/config.toml` and `data/app.db` exist.
- **How to Check It:** Run `python -m pip check` and verify `requirements.txt` parses cleanly.
- **Tests That Must Pass:** `TC-T-01`..`TC-T-05` (`pytest tests/test_data.py -k "not tc_t_06"`).

---

### BUILD-02 — Data Loader, Cleaning & DB Write Helpers (`src/data_loader.py`)
- **Goal:** Implement cached SQLite loaders, deterministic cleaning (remove 3 duplicates, fill 7 missing descriptions, flag positive outliers), and safe parameterized CRUD/mutation helpers with ownership & validation checks.
- **Files:** `src/data_loader.py`
- **User Stories + Feature IDs:** `US-01`, `US-02`, `US-03`, `US-04`, `US-05`, `US-09`, `US-13`, `US-14`, `US-15`, `US-16`, `US-17`, `US-18` (`F-01`, `F-02`, `F-03`, `F-04`, `F-06`, `F-07`, `F-08`, `F-10`)
- **Exact Prompt for the AI:**
  > Write `src/data_loader.py` connecting to `data/app.db` with `PRAGMA foreign_keys = ON`. Implement `@st.cache_data(ttl=60)` loaders: `load_table(table_name)`, `load_all_tables()`, and `load_analysis_view(db_path)`. Implement `clean_transactions(df)` returning `(cleaned_df, quality_summary)` where `quality_summary` contains `duplicates_removed` (3), `missing_descriptions_filled` (7, filled with `"No description"`), and `outliers_flagged` (>=4 using IQR/threshold). Also implement parameterized CRUD helpers (`add_transaction`, `update_transaction`, `delete_transaction`, `add_category`, `upsert_budget`, `add_goal`, `add_goal_contribution`, `toggle_recurring_status`, `run_due_recurring_rules`, `mark_notification_read`, `toggle_user_active`) that clear Streamlit cache after writes and enforce `amount > 0` and category ownership.
- **How to Check It:** Run `python -c "from src.data_loader import load_analysis_view, clean_transactions; df=load_analysis_view(); c, s = clean_transactions(df); print(len(c), s)"`.
- **Tests That Must Pass:** All 6 tests in `tests/test_data.py` (`TC-T-01` through `TC-T-06`).

---

### BUILD-03 — Analysis, Statistics & Export Functions (`src/analysis.py`)
- **Goal:** Implement all KPI formulas, category/payment breakdowns, budget utilization & 80%/100% status classification, savings goal progress, monthly trend series, SciPy statistical tests, IQR outlier detection, and PDF/Excel/CSV export generators.
- **Files:** `src/analysis.py`
- **User Stories + Feature IDs:** `US-06`, `US-07`, `US-08`, `US-10`, `US-11`, `US-12`, `US-13`, `US-14`, `US-15` (`F-05`, `F-06`, `F-07`, `F-09`)
- **Exact Prompt for the AI:**
  > Write `src/analysis.py` with clean, empty-DataFrame-safe functions: `compute_kpis(df)`, `compute_category_breakdown(df)`, `compute_budget_utilization(tx_df, plans_df)`, `compute_goal_progress(tx_df, plans_df)`, `compute_payment_mix(df)`, `compute_monthly_trends(df)`, `weekend_vs_weekday_stats(df)` (using `scipy.stats.mannwhitneyu` on Dining/Shopping/Entertainment expenses), `detect_amount_outliers(df)` (IQR + extreme threshold), `export_excel_bytes(df, summary_dict)`, and `export_pdf_bytes(df, kpis, period_label)` using `fpdf2`. Handle 0-row inputs safely with zero division-by-zero errors.
- **How to Check It:** Run `pytest tests/test_analysis.py -v` and inspect all 7 assertions.
- **Tests That Must Pass:** `TC-T-07` through `TC-T-13` (plus `TC-T-01`–`TC-T-06`).

---

### BUILD-04 — UI Components Refinement & Main Entrypoint (`src/ui.py`, `app.py`)
- **Goal:** Finalize shared Tailwind components and session/auth state in `src/ui.py` and build `app.py` as the fast multipage home entrypoint with login/user switcher, sidebar filters, and executive overview.
- **Files:** `src/ui.py`, `app.py`
- **User Stories + Feature IDs:** `US-01`, `US-06`, `US-07`, `US-16`, `US-17` (`F-01`, `F-05`, `F-10`)
- **Exact Prompt for the AI:**
  > Refine `src/ui.py` so `render_sidebar_filters` handles active/inactive users, date presets, categories, payment methods, and dark/light preview cleanly, and ensure `render_header`, `render_kpi_row`, and `render_insight_box` work seamlessly with `st.iframe`. Create `app.py` with `st.set_page_config(page_title="FinTrack", layout="wide")`, quick authentication / role-persona switcher (Normal User & Admin) plus registration modal, and an Overview launchpad showing live KPIs and links to the 8 pages. Keep cold load under 3 seconds.
- **How to Check It:** Run `streamlit run app.py` and test `AppTest.from_file("app.py").run()`.
- **Tests That Must Pass:** `TC-T-14`, `TC-T-16` (`tests/test_app.py`).

---

### BUILD-05 — Screen `UI-01`: Overview / KPIs (`pages/01_Overview_KPIs.py`)
- **Goal:** Build the primary dynamic dashboard answering `OQ-01`, `OQ-02`, `OQ-04`, `OQ-06`, and `OQ-08`.
- **Files:** `pages/01_Overview_KPIs.py`
- **User Stories + Feature IDs:** `US-01`, `US-06`, `US-07`, `US-08` (`F-01`, `F-05`)
- **Exact Prompt for the AI:**
  > Create `pages/01_Overview_KPIs.py` using `src/data_loader.py`, `src/analysis.py`, and `src/ui.py`. Render the Tailwind header, 4 KPI cards (`Total Income`, `Total Expenses`, `Available Balance`, `Total Savings`), Plotly grouped bar (Monthly Income vs Expense), Plotly Donut (Category Expense Share), Budget & Savings Goal progress indicators, recent notifications snippet, and recent transactions table. Show a friendly empty-state message when filters return 0 rows.
- **How to Check It:** Test all 5 date presets + empty future date range; verify 0 hardcoded numbers (`TC-F-06`, `TC-F-07`, `TC-F-08`, `TC-F-09`).
- **Tests That Must Pass:** `TC-T-15[01_Overview_KPIs.py]`.

---

### BUILD-06 — Screen `UI-02`: Trend (`pages/02_Trend.py`)
- **Goal:** Build monthly cashflow trends, net savings rate, and recurring rules timeline (`OQ-03`, `OQ-07`).
- **Files:** `pages/02_Trend.py`
- **User Stories + Feature IDs:** `US-05`, `US-11` (`F-08`, `F-09`)
- **Exact Prompt for the AI:**
  > Create `pages/02_Trend.py` displaying 3 Trend KPI cards (`Avg Monthly Income`, `Avg Monthly Expense`, `Net Savings Rate %`), a Plotly multi-line time-series chart (`Income`, `Expense`, `Net Cashflow` across `tx_year-tx_month`), a Monthly Net Cashflow bar chart, and the Recurring Rules schedule table showing `frequency`, `next_run_at`, `end_date`, and `status`.
- **How to Check It:** Open `UI-02` and verify Jul–Aug and Oct–Nov peaks appear accurately (`TC-F-11`, `TC-F-16`).
- **Tests That Must Pass:** `TC-T-15[02_Trend.py]`.

---

### BUILD-07 — Screen `UI-03`: Compare (`pages/03_Compare.py`)
- **Goal:** Build Category vs. Budget, Payment Method Mix, and Month-over-Month comparison visuals (`OQ-02`, `OQ-03`, `OQ-05`).
- **Files:** `pages/03_Compare.py`
- **User Stories + Feature IDs:** `US-04`, `US-10`, `US-11` (`F-04`, `F-09`)
- **Exact Prompt for the AI:**
  > Create `pages/03_Compare.py` with a Compare Mode selector (`Category vs Budget`, `Payment Method Mix`, `Month-over-Month`), sorted horizontal bar chart ranking spending categories (#1 highest highlighted), payment method bar chart (`UPI`, `Cash`, `Debit Card`, `Credit Card`, `Bank Transfer`, `Other`), grouped Budget Limit vs Actual Spent chart with 80%/100% reference markers, and category comparison table.
- **How to Check It:** Confirm #1 spending category and UPI % share match `data/validation_report.md` (`TC-F-10`).
- **Tests That Must Pass:** `TC-T-15[03_Compare.py]`.

---

### BUILD-08 — Screen `UI-04`: EDA & Statistics (`pages/04_EDA_Statistics.py`)
- **Goal:** Build distribution analysis, weekend vs. weekday statistical test, and outlier exploration (`OQ-02`, `OQ-05`).
- **Files:** `pages/04_EDA_Statistics.py`
- **User Stories + Feature IDs:** `US-10`, `US-11` (`F-09`)
- **Exact Prompt for the AI:**
  > Create `pages/04_EDA_Statistics.py` displaying 4 statistical KPI cards (`Mean`, `Median`, `Std Dev`, `IQR Outliers`), a Plotly Box Plot comparing Weekday (`Mon–Thu`) vs Weekend (`Fri–Sun`) Food/Shopping/Entertainment spending, a Plotly amount distribution histogram, a Tailwind `render_insight_box` showing the SciPy Mann-Whitney U statistic & p-value, and a per-category descriptive statistics table (`count`, `mean`, `median`, `std`, `min`, `max`).
- **How to Check It:** Verify p-value < 0.05 and weekend mean > weekday mean (`TC-F-12`, `TC-T-12`).
- **Tests That Must Pass:** `TC-T-15[04_EDA_Statistics.py]`, `TC-T-12`, `TC-T-13`.

---

### BUILD-09 — Screen `UI-05`: Insights (`pages/05_Insights.py`)
- **Goal:** Build interactive Budgets (with 80%/100% alerts), Savings Goals & Contributions, Notification Center (mark read), and Pattern Callout boxes (`OQ-04`, `OQ-06`, `OQ-08`).
- **Files:** `pages/05_Insights.py`
- **User Stories + Feature IDs:** `US-08`, `US-13`, `US-14`, `US-15`, `US-16` (`F-06`, `F-07`, `F-10`)
- **Exact Prompt for the AI:**
  > Create `pages/05_Insights.py` with KPI cards (`Budgets >= 80%`, `Active Goals`, `Unread Alerts`), monthly Budget CRUD + visual progress bars with amber (80%) and red (100%) warning badges, Savings Goals progress bars + Add Contribution form + Complete Goal toggle, In-App Notification Center with `Mark as Read` / `Mark All Read` updating `notifications.is_read` in `data/app.db`, and Tailwind Insight Boxes summarizing the 4 embedded dataset patterns.
- **How to Check It:** Trigger an 80%/100% expense and mark an alert read; verify DB persistence (`TC-F-13`, `TC-F-14`, `TC-F-15`).
- **Tests That Must Pass:** `TC-T-15[05_Insights.py]`.

---

### BUILD-10 — Screen `UI-06`: Data + Download (`pages/06_Data_Download.py`)
- **Goal:** Build Income/Expense/Category/Recurring CRUD forms, searchable/paginated ledger table, and CSV/Excel/PDF downloads (`OQ-07`, `OQ-09`).
- **Files:** `pages/06_Data_Download.py`
- **User Stories + Feature IDs:** `US-02`, `US-03`, `US-04`, `US-05`, `US-09`, `US-12` (`F-02`, `F-03`, `F-04`, `F-08`, `F-09`)
- **Exact Prompt for the AI:**
  > Create `pages/06_Data_Download.py` with tabs for `[Browse & Export]`, `[Add / Edit / Delete Transaction]`, `[Categories]`, and `[Recurring Rules]`. Include keyword search, min/max amount sliders/inputs, sorting, and 20-row pagination. Add working `st.download_button` exports for CSV, Excel (`.xlsx`), and PDF summary (`fpdf2`) matching the filtered slice to exact decimal precision. Include a "Run Due Recurring Rules" idempotent action button.
- **How to Check It:** Add/edit/delete a test transaction, verify negative amount rejection, paginate, and download CSV/Excel/PDF (`TC-F-02`–`TC-F-05`, `TC-F-16`, `TC-F-17`, `TC-F-18`).
- **Tests That Must Pass:** `TC-T-15[06_Data_Download.py]`.

---

### BUILD-11 — Screen `UI-07`: Data Quality & Admin (`pages/07_Data_Quality.py`)
- **Goal:** Build the Data-Quality Audit dashboard (missingness, duplicates, outliers, FK checks) and privacy-preserving Admin Governance panel (`OQ-10`).
- **Files:** `pages/07_Data_Quality.py`
- **User Stories + Feature IDs:** `US-17`, `US-18` (`F-01`, `F-04`, `F-10`)
- **Exact Prompt for the AI:**
  > Create `pages/07_Data_Quality.py` showing 4 Quality/Admin KPI cards (`Missing Descriptions`, `Duplicate Rows`, `FK Violations`, `Active Users`), a Plotly bar chart of missingness/anomalies, a Plotly monthly user registration trend line (`users.created_at`), a flagged anomalies table (listing the 3 duplicates and 4 outliers), and an `ADMIN`-gated governance panel to activate/deactivate users and manage global default categories without displaying private user transaction rows.
- **How to Check It:** Verify Admin vs Normal User role separation and confirm 0 private transactions appear in Admin view (`TC-F-20`).
- **Tests That Must Pass:** `TC-T-15[07_Data_Quality.py]`.

---

### BUILD-12 — Screen `UI-08`: About, Profile & Preferences (`pages/08_About.py`)
- **Goal:** Build Profile & Notification Preferences, Password Update/Reset workflow, Dark/Light theme preview, OQ navigation map, and methodology documentation.
- **Files:** `pages/08_About.py`
- **User Stories + Feature IDs:** `US-01`, `US-16`, `US-17` (`F-01`, `F-10`)
- **Exact Prompt for the AI:**
  > Create `pages/08_About.py` with a Profile & Preferences form (`full_name`, `preferred_currency` formatting-only notice, `email_alerts_enabled`, password change, and time-limited reset token demo), architecture overview (5-table SQLite schema, 37-column view, `SEED=42` synthetic Indian dataset disclaimer), and an interactive OQ (`OQ-01`–`OQ-10`) to Screen guide.
- **How to Check It:** Update preferences, test password reset expiry check, and confirm persistence (`TC-F-19`).
- **Tests That Must Pass:** `TC-T-15[08_About.py]`.

---

### BUILD-13 — Full Test Suite Execution (`pytest` + Manual Functional Audit)
- **Goal:** Run the complete `pytest` suite (`test_data.py`, `test_analysis.py`, `test_app.py`), verify all 23 automated tests pass, and record functional test results (`TC-F-01`–`TC-F-20`).
- **Files:** `tests/test_data.py`, `tests/test_analysis.py`, `tests/test_app.py`, `docs/13_Test_Cases.docx`
- **User Stories + Feature IDs:** All (`US-01`–`US-18`, `F-01`–`F-10`)
- **Exact Prompt for the AI:**
  > Run `pytest tests/ -v` and fix any remaining defects in `src/` or `pages/` until all 23 tests (`TC-T-01` through `TC-T-16`, including all 8 parametrized page renders and `< 3.0s` cold load) pass with zero failures. Walk through `TC-F-01` through `TC-F-20` and document observed outcomes.
- **How to Check It:** Terminal reports `23 passed in <Xs>` with exit code `0`.
- **Tests That Must Pass:** All 23 tests in `tests/test_data.py`, `tests/test_analysis.py`, and `tests/test_app.py`.

---

### BUILD-14 — Documentation (`README.md`) & Final RTM Status Sync
- **Goal:** Write a crisp, reviewer-ready `README.md` and update `docs/04_Traceability_Matrix.xlsx` status to `"Verified & Implemented"`.
- **Files:** `README.md`, `docs/04_Traceability_Matrix.xlsx`
- **User Stories + Feature IDs:** All (`BR-01`–`BR-16`, `OQ-01`–`OQ-10`)
- **Exact Prompt for the AI:**
  > Write `README.md` covering project overview, 5-table SQLite schema + ER diagram preview, installation, running `src/generate_data.py`, launching `streamlit run app.py`, running `pytest tests/ -v`, 8-screen guide, and Streamlit Community Cloud deployment steps. Ensure no `.env` or secret files are tracked.
- **How to Check It:** Follow `README.md` commands from scratch in a clean shell and verify every link works.
- **Tests That Must Pass:** `pytest tests/ -v` remains `23 passed`.

---

### BUILD-15 — GitHub Repository & Streamlit Community Cloud Deployment
- **Goal:** Prepare `.gitignore`, push clean repository to GitHub, and deploy live on Streamlit Community Cloud.
- **Files:** `.gitignore`, `requirements.txt`, `app.py`, `data/app.db`
- **User Stories + Feature IDs:** Deployment Readiness (`OBJ-05`)
- **Exact Prompt for the AI:**
  > Create `.gitignore` excluding `__pycache__/`, `.pytest_cache/`, `.env`, and temporary local artifacts while keeping `data/app.db`, `.streamlit/config.toml`, and `requirements.txt` tracked for Streamlit Community Cloud. Verify `git status`, push to GitHub, and deploy `app.py` on Streamlit Community Cloud (`share.streamlit.io`).
- **How to Check It:** Open the live Streamlit Community Cloud URL on desktop and mobile (< 640px) and verify all 8 pages load from `data/app.db` without errors.
- **Tests That Must Pass:** Live smoke check of `UI-01`–`UI-08` + `pytest tests/ -v` on CI/local.

---

## 4. Definition of Done (DoD)
A FinTrack release is **Done** only when all of the following hold true:
1. **100% Must BRs Satisfied:** All 10 `Must` Business Requirements (`BR-01`–`BR-05`, `BR-07`, `BR-11`, `BR-12`, `BR-14`, `BR-16`) plus `Should`/`Could` targets work end-to-end against `data/app.db` with zero hardcoded KPIs.
2. **100% OQ Resolution:** All 10 Operational Questions (`OQ-01`–`OQ-10`) are answered accurately across `UI-01`–`UI-08`.
3. **All Automated Tests Pass:** `pytest tests/ -v` reports **23/23 passed** (`test_data.py`, `test_analysis.py`, `test_app.py`), including cold load `< 3.0s` and `0` FK violations.
4. **Functional Checklist Verified:** All 20 Functional Test Cases (`TC-F-01`–`TC-F-20`) pass manual/interactive verification.
5. **Documentation & RTM Complete:** `README.md` and `docs/01`–`docs/14` are complete and `docs/04_Traceability_Matrix.xlsx` shows 0 coverage gaps.
6. **Live Deployment:** App runs cleanly on Streamlit Community Cloud from the public/clean GitHub repository with no secrets committed.

---

## 5. Quick Command Reference

```powershell
# 1. Install pinned dependencies
pip install -r requirements.txt

# 2. (Optional) Regenerate deterministic SQLite DB, Excel & CSVs (SEED=42)
python src/generate_data.py

# 3. Run the Streamlit multipage application
streamlit run app.py

# 4. Run the full automated test suite
pytest tests/ -v
```

---

## 6. Viva / Defense Notes (10 Likely Questions & Short Answers)

1. **Q: Why does FinTrack use a 5-table schema (`users`, `categories`, `financial_plans`, `transactions`, `notifications`) instead of 10 separate tables?**
   **A:** Grouping monthly budgets, savings goals, and recurring rules into `financial_plans` (with `plan_type` discrimination) keeps the analytical model within 3–5 tables, simplifies joins into the 37-column `vw_fintrack_analysis` view, and still enforces strict PK/FK and `CHECK` constraints (while our ER critique documents how to split them for high-concurrency MySQL).
2. **Q: How do you prevent hardcoded dashboard numbers?**
   **A:** Every KPI card, Plotly chart, and progress bar queries `data/app.db` via `src/data_loader.py` (`@st.cache_data`) and `src/analysis.py`, so adding or deleting a transaction immediately updates all screens once cache clears.
3. **Q: How does `st.session_state` keep filters synchronized across all 8 pages?**
   **A:** `src/ui.py` initializes persistent keys (`ft_date_preset`, `ft_start_date`, `ft_end_date`, `ft_user`, `ft_categories`, `ft_payment_methods`, `ft_theme`) once in `st.session_state` and renders the same sidebar controls on every page.
4. **Q: Why did you inject intentional missing values, duplicates, and outliers into `data/app.db`?**
   **A:** To demonstrate real-world data engineering: `src/generate_data.py` injects 7 missing descriptions (`2.92%`), 3 duplicate business rows, and 4 positive outliers while passing all SQLite `NOT NULL`/`CHECK`/`FK` constraints, which `clean_transactions()` and `UI-07` systematically detect and clean.
5. **Q: How do you prove that the Weekend Spending Spike in your data is real and not random noise?**
   **A:** `UI-04` and `src/analysis.py` run a SciPy Mann-Whitney U test (`weekend_vs_weekday_stats`) comparing Friday–Sunday vs. Monday–Thursday expenses in Dining/Shopping/Entertainment, verifying `weekend_mean > weekday_mean` with `p < 0.05`.
6. **Q: How do you prevent duplicate recurring transactions?**
   **A:** Recurring rules advance `next_run_at` atomically inside a database transaction only when `status = 'ACTIVE'` and `next_run_at <= today <= end_date`, and generated rows are flagged with `is_recurring_generated = 1`.
7. **Q: How does FinTrack protect user privacy in the Admin screen (`UI-07`)?**
   **A:** Admin queries aggregate `COUNT(DISTINCT user_id)`, `SUM(is_active)`, signup dates, and total transaction counts, and manage global categories (`user_id IS NULL`) without ever querying or displaying individual users' private transaction rows.
8. **Q: Why use `st.iframe` with the Tailwind CSS CDN instead of plain `st.markdown(..., unsafe_allow_html=True)`?**
   **A:** `st.iframe` isolates Tailwind CDN utility styling from Streamlit's own DOM CSS, supports responsive `grid-cols-1 sm:grid-cols-2 lg:grid-cols-4` breakpoints cleanly, and pairs with `html.escape()` to prevent XSS injection.
9. **Q: Why use `Streamlit AppTest` in `tests/test_app.py`?**
   **A:** `streamlit.testing.v1.AppTest` boots `app.py` and all 8 pages headless inside `pytest` without needing a browser, catching import errors, runtime exceptions, empty-filter crashes, and slow cold loads (`> 3.0s`) automatically.
10. **Q: What happens if a user changes their Preferred Currency in Profile Settings (`UI-08`)?**
    **A:** Per `RULE-08` in the BRD, it updates the display preference cleanly and notifies the user rather than silently changing currency symbols without a real exchange-rate conversion.
