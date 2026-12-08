# Project Requirements Document: Revature Expense Manager

**Project 1 – QE Foundations**

---

## 1. Overview

**Revature Expense Manager** is a console-based expense tracking system for small teams or organizations. It consists of:

- A **Python Employee App** for submitting and managing personal expense reports.
- A **Python Manager App** for reviewing, approving, or denying submitted expenses and producing reports.
- A **shared relational database** so both apps see the same data.

This is a **Quality Engineering and Automation** project. You will build the system *and* prove it works.

---

## 2. Project Context and Scope

### 2.1 Technologies used

| Technology | Used for |
|------------|-------------|
| Python 3.x (functions, OOP, modules/packages, exceptions, file I/O, CSV/JSON, context managers, decorators, logging) | Both apps, shared core package, data ingestion |
| SQL (DDL, SELECT, filters, joins, subqueries, GROUP BY/HAVING, aggregates, constraints) | Schema, queries, data-validation checks |
| Relational database: **MySQL or SQLite**, one per team (see Section 8.1). MySQL teams also install `mysql-connector-python` with `pip`. | Shared persistence |
| Git and a remote repository (branching, PRs, merge-conflict resolution) | Collaboration and version control |
| Jira (stories, tasks, bugs, boards) | Backlog and defect tracking |
| Manual test design (EP, BVA, decision tables, state transition, use-case, error guessing, exploratory) | Test design |
| PyTest (fixtures, scopes, parametrization, conftest.py, markers, mocking with `unittest.mock`, custom assertions, exception testing, HTML reporting) | Test automation |
| `unittest` | First unit tests, later migrated to PyTest  |

### 2.2 Out of scope

- Any GUI or web front end, browser automation (Playwright, Cypress, Selenium), API testing, CI/CD, containers.
- Advanced frameworks, ORMs, async code, type-checking tools, or packaging tools.
- Password hashing, real authentication standards, or multi-user concurrency handling.
- Expense reversal after a decision, multi-level approvals, receipts, currencies, notifications.

---

## 3. Learning Objectives

By the end of the project you can:

1. Break a requirement into testable statements and trace each to test cases and automated tests.
2. Design test cases with EP, BVA, decision tables, and state transitions, and justify the technique chosen.
3. Build a layered Python application that is easy to test (no logic inside menus, injectable dependencies).
4. Validate data in two layers: application code and database constraints.
5. Automate unit, integration, SQL-validation, and menu-flow tests in PyTest, with fixtures, parametrization, and mocks.
6. Log, triage, fix, and retest defects using a defect lifecycle in Jira.
7. Work in a Git team flow with branches, pull requests, and conflict resolution.

---

## 4. System Architecture and Design Guidance

### 4.1 Components

```
Employee App (menu)  ─┐                     ┌─ users
                      ├─> Core package ─> DB ┼─ categories
Manager App  (menu)  ─┘   (services,         ├─ expenses
                           validators,        └─ approvals
                           ingestion)
```

Menus only read input and print output. All rules live in the core package so they can be tested without a keyboard.

### 4.2 Suggested repository layout

```
expense-manager/
├── README.md                 # setup, run, and test commands
├── requirements.txt
├── pytest.ini                # markers, paths, report options
├── .gitignore                # venv, __pycache__, *.db, logs, temp reports
├── sql/
│   ├── sqlite/  mysql/       # schema.sql and seed.sql for each engine
│   └── validation/           # data-integrity queries (standard SQL, run on either engine)
├── expense_manager/          # core package
│   ├── exceptions.py  validators.py  config.py  db.py  models.py
│   ├── auth_service.py  expense_service.py  approval_service.py
│   ├── report_service.py  ingestion.py  log_config.py  utils.py
├── employee_app/main.py
├── manager_app/main.py
├── data/                     # seed CSV/JSON, rejects output
├── tests/
│   ├── conftest.py
│   ├── unit/  integration/  sql/  cli/
│   └── data/                 # parametrization files
├── docs/                     # requirements analysis, test plan, test design,
│                             # test cases, RTM, regression plan, defect log, final report
└── reports/                  # CSV exports; final HTML test report in docs/evidence/
```

### 4.3 Design-for-testability rules

- Service functions receive a database connection and the acting user as parameters. They never open global connections.
- Functions that depend on the current date accept an optional `today` argument (default: real date) so boundaries can be tested without waiting.
- Only `employee_app/` and `manager_app/` call `input()` and `print()`.
- A custom exception hierarchy: `ExpenseManagerError` → `ValidationError`, `AuthenticationError`, `AuthorizationError`, `NotFoundError`, `InvalidStateError`, `DataFileError`, `DatabaseError`.
- Use a context manager for database access and a decorator for timing or logging at least once each.

---

## 5. User Stories

### 5.1 Employee App

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-E1 | As an employee, I want to log in with my credentials so that I can securely access my expense reports. | Must | FR-A1–A4 |
| US-E2 | As an employee, I want to submit a new expense with amount, category, description, and date so that I can request reimbursement or track spending. | Must | FR-E1 |
| US-E3 | As an employee, I want to view the status of my submitted expenses so that I know whether they are pending, approved, or denied. | Must | FR-E2 |
| US-E4 | As an employee, I want to edit or delete expenses that are still pending so that I can correct mistakes before review. | Must | FR-E3, FR-E4 |
| US-E5 | As an employee, I want to view a history of all my approved and denied expenses, including manager comments, so that I can track my financial activity. | Must | FR-E5 |
| US-E6 | As an employee, I want clear messages when I enter invalid expense details, and to correct only the faulty field, so that I can fix mistakes without retyping everything. | Must | FR-E1, FR-E3, FR-S5 |
| US-E7 | As an employee, I want other employees to be unable to view or change my expenses (and me theirs), so that my financial data stays private. | Must | FR-A4, FR-E2–E4 |

### 5.2 Manager App

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-M1 | As a manager, I want to log in securely so that I can manage employee expense reports. | Must | FR-A1–A4 |
| US-M2 | As a manager, I want to view all pending expenses so that I can review them efficiently. | Must | FR-M1 |
| US-M3 | As a manager, I want to approve or deny expenses, with a comment, so that employees understand the decision. | Must | FR-M2 |
| US-M4 | As a manager, I want reports by employee, category, or date so that I can analyze spending. | Must | FR-M3 |
| US-M5 | As a manager, I want to export a report to CSV so that I can share it. | Should | FR-M4 |
| US-M6 | As a manager, I want to be prevented from deciding an expense that has already been decided or deleted, so that approvals and denials stay consistent. | Must | FR-M2, FR-S2 |
| US-M7 | As a manager, I want approval, denial, and reporting to be available only to manager accounts, so that employees cannot alter decisions or see company-wide data. | Must | FR-A2, FR-A4 |

### 5.3 Shared / system stories (added)

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-S1 | As a tester, I want to load users and expenses from CSV/JSON files, with bad rows rejected and reported, so that I can create repeatable test data. | Must | FR-S3 |
| US-S2 | As a support engineer, I want key events and errors written to a log so that I can investigate problems. | Must | FR-S4, FR-S5 |

---

## 6. Functional Requirements and Acceptance Criteria

Priorities use MoSCoW. Every requirement ID must appear in your Requirements Traceability Matrix (RTM).

### 6.1 Authentication and access (shared)

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| FR-A1 | Each app asks for username then password and checks them against `users`. Username is trimmed and case-sensitive; password is not trimmed. | Valid credentials open the role menu with the user's full name. Wrong password or unknown user shows the same message: `Invalid username or password.` Empty username or password re-prompts with a message and does **not** count as a failed attempt. | Must |
| FR-A2 | Each app accepts only its own role. | A manager logging in to the Employee App (or the reverse) sees `This account does not have access to this app.` and the app exits. | Must |
| FR-A3 | After 3 consecutive failed logins the app stops. | The third failure prints `Too many failed attempts.` and exits with code 1. A successful login resets the counter. The counter is per run, not stored. | Must |
| FR-A4 | Authorization is enforced in the service layer, not just in menus. | An employee calling a service on another employee's expense gets `AuthorizationError`. A non-manager calling approve/deny/report gets `AuthorizationError`. | Must |

### 6.2 Employee App

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| FR-E1 | Submit an expense: amount, category (numbered list), description, date (Enter = today). Show a summary and ask `Submit? (y/n)`. | Valid data creates one `expenses` row and one `approvals` row with status `pending`, **in one transaction**, and prints the new ID. Each invalid field shows its rule and re-prompts only that field (VR-03 to VR-06). Answering anything other than `y` saves nothing. If the second insert fails, neither row is saved. | Must |
| FR-E2 | View own expenses with a filter: all, pending, approved, denied. | Shows ID, date, category, amount, status, description (truncated to 30 characters). Sorted by date newest first, then ID descending. Only the user's own rows appear. Empty result prints `No expenses found.` | Must |
| FR-E3 | Edit own **pending** expense. Each prompt shows the current value; Enter keeps it. | Same validation as submit. Non-existent, someone else's, or non-pending ID is rejected with a clear message. If the status changed to non-pending after the expense was displayed, the update is refused (`Expense is no longer pending.`). No changes entered prints `No changes made.` | Must |
| FR-E4 | Delete own **pending** expense after confirmation. | Anything other than `y`/`Y` cancels. On confirmation the expense and its approval row are removed together. Same ID, ownership, and stale-status checks as FR-E3. | Must |
| FR-E5 | View history of approved and denied expenses. | Shows status, reviewer full name, review date, and comment (`(no comment)` if empty). Pending expenses are excluded. Sorted by review date newest first. Empty result prints a clear message. | Must |

### 6.3 Manager App

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| FR-M1 | List all pending expenses from all employees. | Shows ID, employee full name, date, category, amount, description. Oldest submission first. Empty result prints `No pending expenses.` | Must |
| FR-M2 | Approve or deny a pending expense with a comment. | Sets `status`, `reviewer_id`, `review_date` (today), and `comment` in one update. Denial requires a comment of 5–200 characters; approval comment is optional, 0–200 (VR-07/08). Only `pending` expenses can be decided. A decision is final. Deciding an already-decided, deleted, or non-existent ID shows a clear error. | Must |
| FR-M3 | Reports by employee, by category, or by date range. | Each report row shows group name, expense count, total submitted, count pending/approved/denied, and total approved. Amounts are rounded to 2 decimals. Date range is inclusive and requires start ≤ end (VR-09). No matching data prints `No data for the selected criteria.` | Must |
| FR-M4 | Export the displayed report to CSV. | File is `reports/<type>_<YYYYMMDD_HHMMSS>.csv` with a header row and 2-decimal amounts. Written with a context manager. If the folder is missing or not writable the user gets a friendly message and the report stays on screen. | Should |

### 6.4 System requirements

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| FR-S1 | Create the schema from `sql/<engine>/schema.sql` for the team's chosen engine (Section 8). | Setup works on a fresh, empty database. Re-running setup does not duplicate seed data or fail. All constraints are enforced by the database, not only by Python. | Must |
| FR-S2 | Enforce the expense lifecycle. | Allowed: submit → `pending`; edit and delete while `pending`; `pending` → `approved`; `pending` → `denied`. Not allowed: any edit, delete, or decision on an `approved` or `denied` expense. | Must |
| FR-S3 | Data ingestion module loads users and expenses from CSV and/or JSON. | Each row is validated with the same validators as the apps. Invalid and duplicate rows are skipped and written to a rejects file with row number and reason. A summary (loaded / rejected / duplicates) is printed and logged. A missing, empty, or malformed file raises `DataFileError` and loads nothing partially. | Must |
| FR-S4 | Use Python `logging` to `logs/expense_manager.log`. | Log entries have timestamp, level, module, and message. INFO for login success/failure (username only), submit, edit, delete, decision, ingestion summary. ERROR for exceptions with the traceback. **Passwords never appear in logs or console.** | Must |
| FR-S5 | Handle errors gracefully. | Expected failures show a short message, never a traceback. Unexpected errors show `Unexpected error. See log.` and are logged with the traceback. Ctrl+C exits cleanly with code 0. A missing or unreachable database shows a clear message and exits with code 1. | Must |

---

## 7. Business and Validation Rules

These rules are the source for your boundary, partition, and decision-table tests. Implement them exactly as written.

| ID | Field | Rule | Valid examples | Invalid examples |
|----|-------|------|----------------|------------------|
| VR-01 | Username | 3–20 characters; letters, digits, underscore only | `emp_ravi`, `abc` | `ab`, `has space`, 21 characters |
| VR-02 | Password | 8–32 characters (enforced on import; at login only non-empty is checked) | `Passw0rd!` | `short`, 33 characters |
| VR-03 | Amount | Number greater than 0 and at most 10,000.00 with at most 2 decimals. Digits and one decimal point only; no currency symbol, comma, sign, or exponent. Surrounding spaces are trimmed. | `0.01`, `10000`, `10000.00`, `12.5` | `0`, `-5`, `10000.01`, `0.001`, `$50`, `1,000`, `1e3`, `nan`, `inf`, `abc`, empty |
| VR-04 | Description | After trimming, 1–200 characters. Any Unicode allowed. | 1 char, 200 chars | empty, spaces only, 201 chars |
| VR-05 | Category | Must be one of the seeded categories (selected by number) | `1`–`6` | `0`, `7`, `abc`, empty |
| VR-06 | Expense date | `YYYY-MM-DD`, a real calendar date, not after today, not earlier than 90 days before today. Exactly 90 days ago is valid; 91 is not. | today, today − 90 days, `2024-02-29` (leap day, only if within 90 days) | `2026-02-30`, `12-10-2026`, tomorrow, today − 91 days |
| VR-07 | Denial comment | Required; 5–200 characters after trimming | `Missing receipt` | empty, 4 characters, 201 characters |
| VR-08 | Approval comment | Optional; 0–200 characters | empty, `OK` | 201 characters |
| VR-09 | Report date range | Both dates valid `YYYY-MM-DD` (calendar check only; the 90-day and future rules do not apply); start ≤ end | same-day range | start after end, bad format |
| VR-10 | Expense ID input | Positive whole number | `7` | `0`, `-1`, `1.5`, `abc`, empty |
| VR-11 | Menu choice | Whole number within the menu range | `1` | empty, `abc`, out of range, `1.5` |

---

## 8. Data Model

### 8.1 Database engine

Associates can choose either **MySQL** or **SQLite** for the shared database. Each team picks one engine and uses it for the whole project. Business rules, acceptance criteria, and test requirements are identical for both.

| | MySQL | SQLite |
|---|-------|--------|
| Python access | `mysql-connector-python`, installed with `pip` | Built-in `sqlite3` module |
| Setup | A MySQL server, one application database and one separate **test** database, and a user with rights to both. Setup steps are written in the team's README. | None; a single `.db` file |
| "Shared" database | Both apps connect to the same server database | Both apps open the same file |
| Parameter placeholder | `%s` | `?` |
| Trade-off | Closer to a production setup; more setup effort | Fastest start; simple for tests |

Rules for supporting both engines:

- All engine-specific code lives in `expense_manager/db.py` and `sql/<engine>/`. Services and menus never import a database driver.
- Services write SQL with `?` placeholders; `db.py` adapts them for MySQL.
- The engine and connection details come from configuration (`config.py`), read from environment variables with `os`. **Credentials are never committed or logged.**
- Data-validation queries in `sql/validation/` use standard SQL so they run unchanged on either engine.
- A starter helper for connecting to either engine is provided in Appendix A.

### 8.2 Schema

Types below are shown in SQLite style; use the MySQL equivalents in `sql/mysql/schema.sql`:

| Item | SQLite | MySQL equivalent |
|------|--------|------------------|
| Primary key | `INTEGER PRIMARY KEY` | `INT AUTO_INCREMENT PRIMARY KEY` |
| Unique text columns | `TEXT` | `VARCHAR(n)` (for example `VARCHAR(20)` for `username`; MySQL cannot index unrestricted `TEXT` for UNIQUE) |
| `amount` | `REAL` | `DECIMAL(10,2)` |
| Dates | `TEXT` (`YYYY-MM-DD`) | `DATE` / `DATETIME` |
| Table engine | n/a | InnoDB (required for foreign keys) |
| CHECK constraints | Enforced | Enforced from MySQL 8.0.16; **ignored silently in older versions**, so verify the version and test the constraint |

**`users`**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | |
| username | TEXT | NOT NULL, UNIQUE | Login name (VR-01) |
| password | TEXT | NOT NULL | Plain text, for this exercise only |
| role | TEXT | NOT NULL, CHECK in (`employee`,`manager`) | |
| full_name | TEXT | NOT NULL | Shown in lists and reports |

**`categories`**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | |
| name | TEXT | NOT NULL, UNIQUE | Travel, Meals, Lodging, Office Supplies, Training, Other |

**`expenses`**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | |
| user_id | INTEGER | NOT NULL, FK → `users.id` | Owner |
| category_id | INTEGER | NOT NULL, FK → `categories.id` | |
| amount | REAL | NOT NULL, CHECK > 0 AND ≤ 10000 | |
| description | TEXT | NOT NULL, CHECK trimmed length 1–200 | |
| expense_date | TEXT | NOT NULL | `YYYY-MM-DD` (renamed from `date`, which is a SQL keyword) |
| created_at | TEXT | NOT NULL | `YYYY-MM-DD HH:MM:SS` |

**`approvals`**

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY | |
| expense_id | INTEGER | NOT NULL, UNIQUE, FK → `expenses.id` | One approval record per expense |
| status | TEXT | NOT NULL, DEFAULT `pending`, CHECK in (`pending`,`approved`,`denied`) | |
| reviewer_id | INTEGER | NULL, FK → `users.id` | Null until reviewed |
| comment | TEXT | NULL | Manager feedback |
| review_date | TEXT | NULL | `YYYY-MM-DD`; null until reviewed |

Consistency rule (enforce with a CHECK or validation queries): a `pending` row has null `reviewer_id` and `review_date`; an `approved` or `denied` row has both filled.

### 8.3 Database notes for testers

- SQLite does **not** enforce foreign keys unless `PRAGMA foreign_keys = ON` is run on every connection. MySQL (InnoDB) enforces them by default. On either engine, a test must prove that inserting an expense for a non-existent user fails.
- Amounts stored as `REAL` (SQLite) can drift when summed (for example 0.1 + 0.2). MySQL `DECIMAL` values return to Python as `Decimal` objects; convert them to `float` in `db.py` so the rest of the code behaves the same. Round report values to 2 decimals and include a test for it.
- Use parameterized queries only. Never build SQL by joining strings, and never put a literal `?` inside SQL text (the MySQL adapter replaces every `?`).
- Wrap driver errors (`sqlite3.Error` or `mysql.connector.Error`) in the project's `DatabaseError`.

### 8.4 Seed and test data

| Data | Minimum |
|------|---------|
| Managers | 2 |
| Employees | 5 |
| Categories | 6 (listed above) |
| Expenses | 40 across all statuses and all employees, including boundary rows (amount 0.01 and 10000.00, date exactly 90 days old, 200-character description) |
| Bad import file | A separate CSV/JSON with at least 10 invalid rows covering each rule in Section 7, plus duplicates |

---

## 9. Testing Requirements

Testing is the main graded outcome. Test work starts early and is continuous; it is not a final step.

### 9.1 Test strategy by level

| Level | What is tested | How | Minimum |
|-------|----------------|-----|---------|
| Manual | All Must requirements | Documented cases, executed, results recorded | 50 cases, at least 40% negative or boundary |
| Unit (PyTest) | Validators, service rules with a mocked or fake DB, formatting, report math | Parametrized tests, `pytest.raises`, mocks | 60 executed test items |
| Integration (PyTest) | Services with a real temporary database; employee → manager → employee workflows | Fixtures creating a fresh seeded DB per test or module | 15 |
| SQL validation (PyTest) | Data-integrity queries run against the test DB | `.sql` files executed by tests; each expects zero violation rows | 8 queries |
| Menu flow | Employee and Manager menus end to end | `unittest.mock.patch` on `input` and `print` | 6 flows |

"Executed test items" counts each parametrized case separately.

### 9.2 Test documents

1. **Requirements analysis** (early in the project): ambiguities found, assumptions, testable statements, and RTM v1.
2. **Test plan** (early in the project): scope and out-of-scope, approach by level, environments, entry and exit criteria, risks, schedule, roles, deliverables.
3. **Test design document**: the designed test cases and the technique used to derive each one.
4. **Regression and risk plan**: risk-ranked feature list, the regression subset, and the smoke subset with reasons.
5. **RTM (final)**: requirement → manual case → automated test → defect.
6. **Test summary report** (final): see 9.7.

### 9.3 Test automation requirements

| Area | Requirement |
|------|-------------|
| Structure | `tests/` folders per level, `conftest.py` for shared fixtures, `pytest.ini` with registered markers |
| Fixtures | At least 3, including at least two different scopes (for example function-scoped temporary DB, module- or session-scoped seed data), and one fixture that cleans up after itself |
| Parametrization | At least 5 data-driven tests; at least 2 read their data from a CSV or JSON file in `tests/data/` |
| Mocking | At least 5 tests using `unittest.mock`: mock `input`, a fixed `today` value, and a forced database error to prove error handling |
| Exceptions | Every custom exception is raised and asserted in at least one test using `pytest.raises` |
| Custom assertions | At least 2 reusable helpers, for example `assert_expense_status(conn, id, status)` and `assert_no_rows(conn, sql)` |
| Markers | `smoke`, `regression`, `negative`, `boundary`, `integration`, `sql`, `cli`. Smoke subset: 10 or fewer tests that run in under 10 seconds. |
| Traceability | Each test docstring lists the requirement IDs it covers, for example `Covers: FR-E1, VR-03` |
| Independence | Tests never depend on run order or on the real application database. SQLite teams use a temporary or in-memory database; MySQL teams use the dedicated test database, which fixtures create and clear. |
| Engine layer | At least 3 integration tests (for example in `tests/integration/test_db_layer.py`) cover engine-specific behavior: foreign-key enforcement, CHECK constraint enforcement, and driver errors wrapped as `DatabaseError` |
| Reporting | An HTML test report, committed to `docs/evidence/` for the final run |
| Known defects | A test that fails because of an open defect may be marked `xfail` or `skip` with the Jira ID in the reason, never deleted |

### 9.4 SQL validation checks (minimum list)

Write these as standard-SQL `.sql` files in `sql/validation/` (so they run on either engine) and run them from PyTest:

1. Orphan expenses (no matching user).
2. Orphan approvals (no matching expense).
3. Expenses with no approval row.
4. Expenses with more than one approval row.
5. `pending` approvals that have a reviewer or review date.
6. `approved`/`denied` approvals missing reviewer, review date, or with a non-manager reviewer.
7. Expenses with amount outside 0–10,000 or description length outside 1–200.
8. Total per employee and per category equals the sum shown by the report service (compare SQL result to Python result).

### 9.5 Defect management

- Log defects in Jira using a standard defect lifecycle. Required fields: summary, steps to reproduce, expected, actual, severity, priority, environment, evidence (log or screenshot text), related requirement and test case.
- At least **10 defects** in total, at least **3** found in another team's application during the peer bug bash.
- Show at least one defect through the full cycle (new → fixed → retested → closed) and one that was reopened or rejected, with reasons.
- Severity must be justified. Do not log the same defect twice.

### 9.6 Test effectiveness check

To show your tests can detect failures, deliberately introduce **3 small defects** in a scratch branch (for example change `<=` to `<` in the amount check, skip the ownership check, return the wrong status). For each, record which test failed, or log a gap and add a test. Revert using Git. Record results in `docs/mutation-check.md`.

### 9.7 Test exit criteria and final report

The release candidate is accepted when:

- All Must requirements have at least one executed manual case and one automated test, and appear in the RTM.
- 100% of smoke tests and all non-`xfail` automated tests pass in the final run on a clean clone.
- No open Critical or High defects. Any open Medium/Low defects are listed with a reason.
- Two full manual execution cycles are recorded (cycle 2 after fixes, limited to the regression subset).
- Test summary report is complete: scope, execution results table, defect summary by severity and status, requirement coverage percentage, automation summary, test effectiveness check results, known issues and risks, and a go/no-go recommendation.

---

## 10. Engineering Practices

| Area | Requirement |
|------|-------------|
| Git | Remote repository shared by the pair. One feature branch per Jira item, named `feature/EM-<id>-short-name`. Merge through pull requests reviewed by the other team member. Commit messages start with the Jira key. No direct commits to `main` after the first setup commit. At least one merge conflict resolved and described in `docs/git-notes.md`. Both members have meaningful commits and reviews. |
| Jira | Project with epics matching Section 6 areas, stories from Section 5, tasks for work, bugs for defects. Board columns reflect the workflow used. |
| Code | Follow the naming and structure in Section 4. Docstrings on public functions. No credentials in logs. |
| Documentation | `README.md` with setup, run, test, and report commands; `docs/` as listed in Section 11. |
| Dependencies | Keep `requirements.txt` accurate (PyTest and the HTML report plugin at minimum, plus `mysql-connector-python` for MySQL teams). Use a virtual environment. |

---

## 11. Deliverables Checklist

| # | Deliverable | Location |
|---|-------------|----------|
| 1 | Employee App and Manager App | `employee_app/`, `manager_app/` |
| 2 | Core package | `expense_manager/` |
| 3 | Schema and seed data for the chosen engine, validation queries, database setup steps in the README | `sql/<engine>/`, `sql/validation/`, `data/` |
| 4 | Requirements analysis, test plan, test design, regression/risk plan | `docs/` |
| 5 | Manual test cases with execution results (2 cycles) | `docs/test-cases/` |
| 6 | PyTest suite with `conftest.py`, `pytest.ini`, test data | `tests/` |
| 7 | HTML test report from the final run | `docs/evidence/` |
| 8 | RTM | `docs/rtm.md` |
| 9 | Defect log (Jira export or summary table) | `docs/defects.md` |
| 10 | Test effectiveness check | `docs/mutation-check.md` |
| 11 | Git notes (conflict, review practice) | `docs/git-notes.md` |
| 12 | Test summary report | `docs/test-summary.md` |
| 13 | Demo (15 minutes per pair: both apps, test run, report, defects) and individual Q&A | Live |

---

## 12. Definition of Done

A feature is done when the requirement is implemented; validations and error messages are as specified; at least one positive and one negative automated test exist; logged events are present; the code is reviewed and merged by PR; the Jira item is closed; and the RTM is updated.

---

## 13. Evaluation Criteria

Each team is evaluated on the application, the test work, and collaboration. Testing and quality work account for about 55 of the 100 points.

| Area | Points | What meets expectations |
|------|--------|-------------------------|
| Functional completeness and correctness | 15 | All Must requirements work as specified, the rules in Section 7 are enforced, and errors produce clear messages |
| Code quality and structure | 10 | Layered design; custom exceptions; logging; no duplicated validation; readable names and docstrings |
| Database design and SQL validation | 10 | Normalized schema with constraints enforced by the database; validation queries are correct and automated |
| Test design and documentation | 20 | Requirements analysis, test plan, at least 50 clear test cases, complete RTM, and a risk-based regression plan |
| Test automation | 25 | Minimum counts and framework features in 9.1 and 9.3 are met; assertions are meaningful; fixtures, mocks, and parametrization are used appropriately; tests are independent and traceable |
| Defect management and execution evidence | 5 | Clear, well-classified defects taken through the lifecycle; execution results recorded in two cycles; test effectiveness check completed |
| Git and collaboration | 5 | Feature branches, pull requests, reviews, conflict resolution, and balanced contributions |
| Demo, final report, and Q&A | 10 | Clear demonstration, an honest test summary, and each member able to explain their own code and tests |

---

## Appendix A: Database Helper (starter)

One helper supports both engines. Settings come from environment variables, so no credentials are stored in the repository.

```python
# expense_manager/config.py
import os

DB_ENGINE = os.environ.get("EM_DB_ENGINE", "sqlite")      # "sqlite" or "mysql"
SQLITE_PATH = os.environ.get("EM_SQLITE_PATH", "expense_manager.db")
MYSQL_HOST = os.environ.get("EM_DB_HOST", "localhost")
MYSQL_USER = os.environ.get("EM_DB_USER", "")
MYSQL_PASSWORD = os.environ.get("EM_DB_PASSWORD", "")
MYSQL_DB = os.environ.get("EM_DB_NAME", "expense_manager")
```

```python
# expense_manager/db.py
import sqlite3
from contextlib import contextmanager
from expense_manager import config


def _connect(db_name=None):
    if config.DB_ENGINE == "mysql":
        import mysql.connector
        return mysql.connector.connect(
            host=config.MYSQL_HOST, user=config.MYSQL_USER,
            password=config.MYSQL_PASSWORD, database=db_name or config.MYSQL_DB,
        )
    conn = sqlite3.connect(db_name or config.SQLITE_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def execute(conn, sql, params=()):
    """Run one statement. Write SQL with ? placeholders; they are adapted for MySQL."""
    if config.DB_ENGINE == "mysql":
        cur = conn.cursor(dictionary=True)
        cur.execute(sql.replace("?", "%s"), params)
    else:
        cur = conn.cursor()
        cur.execute(sql, params)
    return cur


@contextmanager
def get_connection(db_name=None):
    conn = _connect(db_name)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# Usage:
# with get_connection() as conn:
#     row = execute(conn, "SELECT * FROM users WHERE username = ?", (name,)).fetchone()
```

Teams extend this to convert `Decimal` amounts to `float` and to wrap `sqlite3.Error` / `mysql.connector.Error` in `DatabaseError`. For tests, pass a test database name (MySQL) or a temporary file or `":memory:"` (SQLite) as `db_name`.

---

## Appendix B: Required Fields for Templates

**Test case:** ID, requirement IDs, title, technique, type (positive/negative), priority, preconditions, steps, test data, expected result, actual result, status (pass/fail/blocked), defect ID, cycle number, executed by, date.

**Defect:** ID, summary, requirement/test case, steps to reproduce, expected, actual, severity, priority, environment (OS, Python version, commit), evidence, status, reporter, assignee, fix commit/PR, retest result.
