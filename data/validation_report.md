# FinTrack — Step 10 Dataset Validation Report

- **Random Seed:** `42` (Python `random` + NumPy)
- **SQLite Foreign Key Check (`PRAGMA foreign_key_check`):** `0 violations` (PASS)
- **Joined Analysis View (`vw_fintrack_analysis`):** `37 columns` (Target: 30–40), `240 rows`

## 1. Table Row Counts
| Table | Role | Planned Rows | Generated Rows | Status |
|---|---|---:|---:|---|
| `users` | Master | 15 | 15 | PASS |
| `categories` | Master | 20 | 20 | PASS |
| `financial_plans` | Master | 36 | 36 | PASS |
| `transactions` | Main Fact | 240 | 240 | PASS |
| `notifications` | Event Fact | 60 | 60 | PASS |

## 2. Range & Allowed-Value Checks
- `transactions.amount <= 0`: **0** (PASS)
- `financial_plans.target_amount <= 0`: **0** (PASS)
- Invalid `users.role`: **0** (PASS)
- Invalid `transactions.entry_kind`: **0** (PASS)
- Invalid `transactions.payment_method`: **0** (PASS)

## 3. Embedded Analytical Patterns (Discoverable in Analysis)
1. **Weekend Dining/Shopping/Entertainment Spike:** Fri–Sun average spend is **INR 1,553.96** vs. Mon–Thu average **INR 702.66**.
2. **UPI Dominance on Small Daily Expenses (< INR 1,500):** UPI accounts for **68.9%** of small expenses, while Bank Transfer handles salaries and hostel rent.
3. **Semester-Start (Jul–Aug) & Festive (Oct–Nov) Surge:** Peak months average **INR 54,250.36/month** vs. **INR 15,236.60/month** in non-peak months, driving `BUDGET_80`/`BUDGET_100` alerts.
4. **Payday-Driven Savings Contributions:** **33** goal contributions occur in days 1–7 of the month right after salary/stipend credits.

## 4. Intentional Data-Quality Issues (For Step 10+ Cleaning)
- **Missing Values (~2.9%):** `7` out of `240` rows (`2.92%`) in `transactions.description` are `NULL`/empty (plus `users.profile_image` for admins/new users).
- **Duplicate Business Records:** `3` duplicate transaction rows (distinct `transaction_id` PKs, identical user/category/amount/date/description).
- **Positive Outliers:** `4` extreme positive amounts (`>= INR 19,999`) flagged below:
  - `transaction_id=234`, `user_id=1`, `EXPENSE`, **INR 48,500.00** — Emergency laptop motherboard & SSD replacement (Koramangala)
  - `transaction_id=235`, `user_id=2`, `EXPENSE`, **INR 35,000.00** — Annual certification & laptop upgrade (Kochi)
  - `transaction_id=236`, `user_id=3`, `INCOME`, **INR 125,000.00** — Smart India Hackathon National Winner Prize
  - `transaction_id=237`, `user_id=5`, `EXPENSE`, **INR 19,999.00** — Udaipur & Jaipur group music festival passes
