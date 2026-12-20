# LifeLink – Blood Bank and Donor Management System

A complete desktop DBMS mini project prototype built strictly with **Python 3.x**, **Tkinter (`ttk`)**, **MySQL Connector/Python**, and **MySQL 8.0.46**, following the academic report [dbmsmini.pdf](dbmsmini.pdf).

## Project Structure

```text
dbms mini/
├── main.py                      # App entry point, Login screen & 12-item Sidebar shell
├── config.py                    # DB settings loader & healthcare UI theme constants
├── database.py                  # MySQL Connector/Python wrapper & error translator
├── ui_components.py             # Reusable modern Tkinter cards, tables, modals, charts
├── modules/
│   ├── __init__.py
│   ├── dashboard.py             # 8 live KPI cards, charts, urgent requests, expiring units
│   ├── donors.py                # Donor CRUD, search, blood-group & city filters
│   ├── blood_banks.py           # Blood Bank CRUD & live collection totals
│   ├── donation_camps.py        # Donation Camp CRUD & schedule filter
│   ├── donations.py             # Record donations (auto-creates Blood_Units via trigger)
│   ├── inventory.py             # Blood_Units stock view & sp_expire_units() execution
│   ├── hospitals.py             # Hospital CRUD & request counts
│   ├── blood_requests.py        # Submit/filter/reject blood requests & vw_pending_requests
│   ├── blood_issues.py          # Transactional issue via sp_issue_blood() with rollback
│   ├── reports.py               # 9 live DBMS report tabs (JOIN, GROUP BY, HAVING, EXISTS, NOT IN, EXPLAIN)
│   └── audit_logs.py            # Live Audit_Log viewer
├── sql/
│   ├── lifelink_database.sql    # Exact schema (10 tables, 4 indexes, 2 functions, 6 triggers, 2 procedures, 4 views, sample data, DCL)
│   └── report_queries.sql       # Chapter 5 & 7 verification queries (Q1–Q7, EXPLAIN, negative tests)
├── requirements.txt
└── README.md
```

## Database Architecture (`lifelink_db`)

- **10 Tables:** `Blood_Groups`, `Blood_Banks`, `Donors`, `Donation_Camps`, `Donations`, `Blood_Units`, `Hospitals`, `Blood_Requests`, `Issue_Records`, `Audit_Log`
- **4 Indexes:** `idx_donor_group_city`, `idx_donation_donor`, `idx_unit_group_status`, `idx_request_status`
- **2 User-Defined Functions:** `fn_donor_age()`, `fn_is_eligible()`
- **6 Triggers:** `trg_donor_age_check`, `trg_donation_eligibility`, `trg_create_blood_unit`, `trg_validate_issue`, `trg_mark_unit_issued`, `trg_audit_unit_status`
- **2 Stored Procedures:** `sp_issue_blood()`, `sp_expire_units()`
- **4 Views:** `vw_available_stock`, `vw_donor_summary`, `vw_expiring_units`, `vw_pending_requests`
- **3 DCL Demo Users:** `ll_admin`, `ll_labtech` (`UPDATE` on `Blood_Units` revoked), `ll_hospital`

## Prerequisites

1. **Python 3.10+** (installed from [python.org](https://www.python.org/downloads/) with *"Add Python to PATH"* and *tcl/tk* enabled).
2. **MySQL Community Server 8.0.46** and **MySQL Workbench 8.0** running on `localhost:3306`.

## MySQL Database Setup

1. Open **MySQL Workbench** and connect as `root@localhost:3306`.
2. Open `sql/lifelink_database.sql` and click **Execute (⚡)** to run the entire script.
   - *Note:* If MySQL raises **Error 1418** during `CREATE FUNCTION` because binary logging is enabled, run once first:
     ```sql
     SET GLOBAL log_bin_trust_function_creators = 1;
     ```
3. *(Optional)* Open and run `sql/report_queries.sql` to verify every Chapter 5 & Chapter 7 query (`Q1`–`Q7`, `vw_pending_requests`, `EXPLAIN`, etc.).

## Installation & Running the App

Open a terminal inside the project folder in **Visual Studio Code**:

```powershell
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install MySQL Connector/Python
pip install -r requirements.txt

# 3. Launch LifeLink
python main.py
```

### Login Credentials (Local Demo Accounts)

Use the login screen to connect as any of these MySQL accounts (defined in `sql/lifelink_database.sql` — change passwords for anything beyond local demos):

- `root` — your local MySQL root password (full access)
- `ll_admin` / `Admin@1234` — full access on `lifelink_db`
- `ll_labtech` / `Labtech@1234` — donor, donation, and read-only blood unit access (`UPDATE` on `Blood_Units` revoked)
- `ll_hospital` / `Hospital@1234` — read stock views and submit/view blood requests

You can also supply connection defaults via environment variables: `LIFELINK_DB_HOST`, `LIFELINK_DB_PORT`, `LIFELINK_DB_NAME`, `LIFELINK_DB_USER`, `LIFELINK_DB_PASSWORD`.

## Verification Checklist (from Report Chapter 6)

1. **Dashboard:** Confirm KPI counts match `lifelink_db` (16 donors, 3 banks, 4 hospitals, 18 donations, 4 available units, 2 pending requests, 9 expired units, 5 issued units after seed script).
2. **Donor Validation:** Try registering a donor under 18 years old → rejected by `trg_donor_age_check`.
3. **Donation Automation:** Record a donation for an eligible donor (e.g. donor #11 Nikhil Joshi or #16 Fatima Begum) → `trg_create_blood_unit` automatically adds a `Blood_Units` row (+42 days) and an `Audit_Log` entry.
4. **90-Day Eligibility:** Try recording another donation today for donor #1 → rejected by `trg_donation_eligibility`.
5. **Expiry Management:** Open **Blood Inventory** → click **Run Expiry Management** → calls `sp_expire_units()`.
6. **Transactional Issue & Rollback:** Open **Blood Issue Management** → select Request #3 (`A-`, 1 unit) → click **Issue Blood** → `sp_issue_blood(3)` raises insufficient stock and rolls back to `SAVEPOINT before_issue`.
7. **Reports & Audit Logs:** Open **Reports & Analytics** (including the **EXPLAIN Plan** tab showing `idx_unit_group_status`) and **Audit Logs**.
