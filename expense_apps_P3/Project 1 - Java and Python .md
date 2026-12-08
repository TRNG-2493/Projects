# Project Requirements Document: Revature Expense Manager

**Project 1 – Java and Python**

---

## 1. Overview

**Revature Expense Manager** is a console-based expense tracking system for small teams. It has two applications that share one database:

- A **Python Employee App** for submitting and managing personal expenses.
- A **Java Manager App** for reviewing, approving, or denying expenses and viewing reports.
- A **shared SQLite database** so both apps see the same data.

This is a **Quality Engineering and Automation** project. You will build both apps *and* prove they work with well-designed test cases, exploratory testing, and automated tests in both languages.

---

## 2. Project Context and Scope

### 2.1 Technologies used

| Technology | Used for |
|------------|----------|
| Python 3.x (functions, OOP, modules, exceptions, file I/O, context managers, logging) | Employee App |
| Java 17+ (OOP, collections, exceptions, `java.time`, JDBC) | Manager App |
| SQLite (`sqlite3` in Python, `sqlite-jdbc` in Java) | Shared database |
| SQL (DDL, constraints, SELECT, joins, GROUP BY, aggregates) | Schema, queries, data checks |
| Maven | Building and testing the Manager App |
| PyTest (fixtures, parametrization, markers, `unittest.mock`, `pytest.raises`, HTML report) | Employee App test automation |
| JUnit 5 and Mockito | Manager App test automation |
| Git and a remote repository (branches, pull requests) | Version control and collaboration |
| Jira (stories, tasks, bugs) | Backlog and defect tracking |
| Test design (EP, BVA, decision tables, state transition, error guessing, exploratory testing) | Test design |
| An AI assistant (optional) | Suggesting test ideas that you then review (Section 9.8) |

### 2.2 Prerequisites

You are expected to know these before starting: core Java (OOP, collections, exceptions, `java.time`, file I/O, try-with-resources), JDBC basics, and Maven basics (`mvn test`, `mvn package`).

### 2.3 Learned during the project

You will learn **JUnit 5** and **Mockito** while you build the Manager App. Start with simple unit tests and add more as features arrive (Section 11). A starter is provided in Appendix B. Use only the features listed in Section 9.4.

### 2.4 Out of scope

- Any GUI or web front end, browser automation, API testing, CI/CD, containers.
- Java frameworks (Spring, Hibernate/JPA, Lombok), ORMs, async code, code-coverage tools.
- Password hashing or real security; handling many users at the same time.
- Expense reversal after a decision, receipts, currencies, notifications, bulk data import.

---

## 3. Learning Objectives

By the end of the project you can:

1. Turn requirements into test cases and trace them in a Requirements Traceability Matrix (RTM).
2. Design test cases with EP, BVA, decision tables, and state transitions, and judge which AI-suggested test cases are correct and useful.
3. Build a simple layered app in Python and in Java, with no business logic inside menus.
4. Use SQL constraints and validation queries to protect and check data.
5. Write automated tests with PyTest and with JUnit 5 and Mockito.
6. Log, fix, and retest defects in Jira, and work in a team with Git branches and pull requests.

---

## 4. Architecture and Design Guidance

### 4.1 Components

```
Employee App (Python)            Manager App (Java)
  menu  ->  services  ─┐      ┌─  services  <-  menu
                       ├─> SQLite database <─┤
                       │  users, categories, │
                       │  expenses, approvals│
```

The two apps do not share code. **The database is the shared part.** Both apps must follow the shared data contract (FR-S5).

### 4.2 Suggested repository layout

```
expense-manager/
├── README.md                   # setup, build, run, and test commands for both apps
├── .gitignore                  # venv, __pycache__, *.db, logs/, target/, *.class, IDE folders
├── sql/
│   ├── schema.sql  seed.sql
│   └── validation/             # data-check queries
├── shared-test-data/
│   └── validation_cases.csv    # used by PyTest and JUnit (Section 9.5)
├── employee-app-python/
│   ├── employee_app/           # main.py, menu.py, services.py, validators.py, db.py, exceptions.py
│   ├── tests/                  # conftest.py, unit/, integration/, sql/
│   ├── requirements.txt  pytest.ini
├── manager-app-java/
│   ├── pom.xml
│   ├── src/main/java/...       # Main, Menu, services, dao, validation, exceptions
│   └── src/test/java/...       # unit and integration tests
├── docs/                       # test plan, test cases, RTM, defects, test summary, evidence/
└── reports/                    # CSV exports from the Manager App
```

### 4.3 Design rules

| Rule | Python | Java |
|------|--------|------|
| Menus only read input and print output | Only `menu.py` / `main.py` use `input()` and `print()` | Only `Menu` / `Main` use `Scanner` and `System.out` |
| Services take what they need as parameters | Pass the connection and the logged-in user | Pass the `Connection` and the logged-in user (constructor or method) |
| "Today" can be fixed in tests | Optional `today` argument | Inject a `java.time.Clock` |
| Custom exceptions | `ExpenseManagerError` → `ValidationError`, `AuthenticationError`, `AuthorizationError`, `NotFoundError`, `InvalidStateError`, `DatabaseError` | `ExpenseManagerException` (unchecked) → same six subclasses |
| Database access | Context manager; parameterized queries | try-with-resources; `PreparedStatement` only |

---

## 5. User Stories

### 5.1 Employee App (Python)

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-E1 | As an employee, I want to log in so that I can access my expenses. | Must | FR-A1–A4 |
| US-E2 | As an employee, I want to submit an expense with amount, category, description, and date so that I can request reimbursement. | Must | FR-E1 |
| US-E3 | As an employee, I want to view my expenses and their status so that I know what is pending, approved, or denied. | Must | FR-E2 |
| US-E4 | As an employee, I want to edit or delete expenses that are still pending so that I can fix mistakes. | Must | FR-E3, FR-E4 |
| US-E5 | As an employee, I want to see my reviewed expenses with the manager's comment so that I understand each decision. | Must | FR-E5 |

### 5.2 Manager App (Java)

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-M1 | As a manager, I want to log in so that I can review expenses. | Must | FR-A1–A4 |
| US-M2 | As a manager, I want to see all pending expenses so that I can review them. | Must | FR-M1 |
| US-M3 | As a manager, I want to approve or deny an expense with a comment so that the employee knows why. | Must | FR-M2 |
| US-M4 | As a manager, I want reports by employee and by category so that I can see spending. | Must | FR-M3 |
| US-M5 | As a manager, I want to export a report to CSV so that I can share it. | Should | FR-M4 |

### 5.3 Shared

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-S1 | As a tester, I want both apps to read and write the database the same way so that a decision in one app shows correctly in the other. | Must | FR-S5 |

---

## 6. Functional Requirements and Acceptance Criteria

Every requirement ID must appear in your RTM. **Owner** shows which app implements it.

### 6.1 Authentication and access

| ID | Requirement | Acceptance criteria | Owner | Pri |
|----|-------------|---------------------|-------|-----|
| FR-A1 | Log in with username and password from `users`. | Valid login shows `Welcome, <full name>`. Wrong username or password shows `Invalid username or password.` Empty input re-prompts and does not count as a failed attempt. | Both | Must |
| FR-A2 | Each app accepts only its own role. | A manager in the Employee App, or an employee in the Manager App, sees `This account does not have access to this app.` and the app exits. | Both | Must |
| FR-A3 | Stop after 3 failed logins in a row. | Third failure prints `Too many failed attempts.` and exits with code 1. | Both | Must |
| FR-A4 | Services check who is acting, not just the menus. | An employee acting on another employee's expense gets `AuthorizationError`. A non-manager calling approve, deny, or reports gets `AuthorizationException`. | Both | Must |

### 6.2 Employee App

Menu: `1` Submit expense, `2` View my expenses, `3` Edit pending expense, `4` Delete pending expense, `5` Review history, `0` Exit.

| ID | Requirement | Acceptance criteria | Owner | Pri |
|----|-------------|---------------------|-------|-----|
| FR-E1 | Submit an expense: amount, category (numbered list), description, date (Enter = today). | Valid data saves one `expenses` row and one `approvals` row with status `pending`, together, and prints the new ID. An invalid field shows its rule and asks for that field again (VR-01 to VR-04). | Python | Must |
| FR-E2 | View own expenses: all, or filtered by status. | Shows ID, date, category, amount, status. Newest date first. Only the user's own expenses. Nothing found prints `No expenses found.` | Python | Must |
| FR-E3 | Edit own pending expense. Enter keeps the current value. | Same validation as submit. A missing, someone else's, or non-pending expense is refused with a clear message; non-pending shows `Expense is no longer pending.` | Python | Must |
| FR-E4 | Delete own pending expense after `y` confirmation. | Anything except `y`/`Y` cancels. The expense and its approval row are removed together. Same checks as FR-E3. | Python | Must |
| FR-E5 | View review history (approved and denied only). | Shows status, reviewer name, review date, and comment (`(no comment)` if empty). Newest review first. | Python | Must |

### 6.3 Manager App

Menu: `1` List pending expenses, `2` Review an expense, `3` Reports, `0` Exit.

| ID | Requirement | Acceptance criteria | Owner | Pri |
|----|-------------|---------------------|-------|-----|
| FR-M1 | List all pending expenses. | Shows ID, employee name, date, category, amount, description. Oldest first. Nothing found prints `No pending expenses.` | Java | Must |
| FR-M2 | Approve (`a`) or deny (`d`) a pending expense with a comment. | Sets `status`, `reviewer_id`, `comment`, and `review_date` (today). Denial needs a comment (VR-05); approval comment is optional (VR-06). A decided, deleted, or missing ID shows a clear error and changes nothing. | Java | Must |
| FR-M3 | Reports by employee and by category. A report by date range is a Should. | Each row shows name, count, total amount, and total approved, with 2 decimals. Date range is inclusive (VR-07). No data prints `No data for the selected criteria.` | Java | Must |
| FR-M4 | Export the shown report to CSV. | Writes `reports/<type>_<YYYYMMDD_HHMMSS>.csv` with a header row. If the file cannot be written, a friendly message is shown and the report stays on screen. | Java | Should |

### 6.4 System

| ID | Requirement | Acceptance criteria | Owner | Pri |
|----|-------------|---------------------|-------|-----|
| FR-S1 | Create the database from `sql/schema.sql` and `sql/seed.sql`. | Works on an empty database. Constraints are enforced by the database, not only by code. | Shared SQL | Must |
| FR-S2 | Expense lifecycle. | `pending` → `approved` or `denied`. Edit and delete only while `pending`. A decision is final. | Both | Must |
| FR-S3 | Logging. | Python logs to `logs/employee_app.log`, Java to `logs/manager_app.log`. Each entry has time, level, and message. Log logins, submits, edits, deletes, decisions, and errors. **Passwords are never logged or printed.** | Both | Must |
| FR-S4 | Friendly error handling. | Expected errors show a short message, never a traceback or stack trace. Unexpected errors show `Unexpected error. See log.` If `EM_DB_PATH` is missing or the database cannot be opened, show a clear message and exit with code 1. | Both | Must |
| FR-S5 | Shared data contract (Section 8.3). | Data written by one app is read correctly by the other. Checked by the cross-app test cases in Section 9.6. | Both | Must |

---

## 7. Validation Rules

Use these rules for your boundary and partition tests. Implement them exactly as written.

| ID | Field | Rule | Valid | Invalid |
|----|-------|------|-------|---------|
| VR-01 | Amount | Greater than 0, at most 10,000.00, at most 2 decimals, digits and one decimal point only | `0.01`, `10000`, `12.5` | `0`, `-5`, `10000.01`, `0.001`, `$50`, `abc`, empty |
| VR-02 | Description | 1–200 characters after trimming | 1 char, 200 chars | empty, spaces only, 201 chars |
| VR-03 | Category | A number from the category list | `1`–`6` | `0`, `7`, `abc`, empty |
| VR-04 | Expense date | `YYYY-MM-DD`, a real date, not in the future, not more than 90 days ago | today, exactly 90 days ago | `2026-02-30`, `12-10-2026`, tomorrow, 91 days ago |
| VR-05 | Denial comment | Required, 5–200 characters after trimming | `Missing receipt` | empty, 4 chars, 201 chars |
| VR-06 | Approval comment | Optional, 0–200 characters | empty, `OK` | 201 chars |
| VR-07 | Report date range | Both dates valid `YYYY-MM-DD`; start ≤ end | same-day range | start after end, bad format |
| VR-08 | Expense ID | Positive whole number | `7` | `0`, `-1`, `1.5`, `abc`, empty |
| VR-09 | Menu choice | Whole number shown in the menu | `1` | empty, `abc`, out of range |

---

## 8. Data Model

### 8.1 Database setup

- One SQLite file shared by both apps. Both apps read its path from the environment variable **`EM_DB_PATH`**. The README shows how to set it.
- Turn on foreign keys on **every connection** in both apps (`PRAGMA foreign_keys = ON`), and set a busy timeout of about 5 seconds (Appendix A).

### 8.2 Tables

**`users`**

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| username | TEXT | NOT NULL, UNIQUE |
| password | TEXT | NOT NULL (plain text, for this exercise only) |
| role | TEXT | NOT NULL, CHECK in (`employee`, `manager`) |
| full_name | TEXT | NOT NULL |

**`categories`**

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| name | TEXT | NOT NULL, UNIQUE (Travel, Meals, Lodging, Office Supplies, Training, Other) |

**`expenses`**

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| user_id | INTEGER | NOT NULL, FK → `users.id` |
| category_id | INTEGER | NOT NULL, FK → `categories.id` |
| amount | REAL | NOT NULL, CHECK > 0 AND ≤ 10000 |
| description | TEXT | NOT NULL |
| expense_date | TEXT | NOT NULL (`YYYY-MM-DD`) |
| created_at | TEXT | NOT NULL (`YYYY-MM-DD HH:MM:SS`) |

**`approvals`**

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY |
| expense_id | INTEGER | NOT NULL, UNIQUE, FK → `expenses.id` |
| status | TEXT | NOT NULL, DEFAULT `pending`, CHECK in (`pending`, `approved`, `denied`) |
| reviewer_id | INTEGER | NULL, FK → `users.id` |
| comment | TEXT | NULL |
| review_date | TEXT | NULL (`YYYY-MM-DD`) |

### 8.3 Shared data contract (FR-S5)

| Item | Rule |
|------|------|
| Status values | Lowercase: `pending`, `approved`, `denied` |
| Dates | `YYYY-MM-DD`; timestamps `YYYY-MM-DD HH:MM:SS` |
| Amounts | Shown and reported with 2 decimals. Java converts with `BigDecimal.valueOf(rs.getDouble("amount")).setScale(2, RoundingMode.HALF_UP)`; Python uses `round(value, 2)`. Totals must match in both apps. |
| Who writes what | Python writes `expenses` and the first `approvals` row (status `pending`). Java writes only `status`, `reviewer_id`, `comment`, and `review_date`. |
| Pending vs decided | A `pending` row has no reviewer and no review date; a decided row has both. |

### 8.4 Seed data

| Data | Minimum |
|------|---------|
| Managers | 2 |
| Employees | 4 |
| Categories | 6 |
| Expenses | 25 across all statuses and employees, including boundary rows (amount 0.01 and 10000.00, a 200-character description) |

---

## 9. Testing Requirements

Testing is the main graded outcome. Write tests while you build each feature, not at the end.

### 9.1 Test levels and minimums (per team)

| Level | Employee App (PyTest) | Manager App (JUnit 5) |
|-------|-----------------------|-----------------------|
| Designed test cases | 30 in total across both apps, at least 40% negative or boundary, including the 6 cross-app cases in 9.6. Each case is marked **automated** (with the test name) or **manual**. | |
| Unit tests | 20 | 20 |
| Integration tests (real temporary database) | 5 | 4 |
| SQL validation queries (9.3) | 5 | — |
| Menu-flow tests | 1 | 1 |

Each parametrized case counts as one test. Run by hand only the designed cases that are not automated, plus the cross-app cases.

### 9.2 PyTest requirements

- `tests/` with `unit/`, `integration/`, `sql/`, and a `conftest.py`.
- At least 2 fixtures, including a temporary database that is created and removed for each test.
- At least 3 parametrized tests; at least 1 reads its data from `shared-test-data/validation_cases.csv`.
- At least 3 tests use `unittest.mock` (for example `input`, a fixed `today`, a forced database error).
- Each custom exception is checked with `pytest.raises` at least once.
- Markers: `smoke`, `negative`, `boundary`, `integration`.
- Each test docstring lists what it covers, for example `Covers: FR-E1, VR-01`.
- HTML report from the final run saved in `docs/evidence/`.

### 9.3 SQL validation queries

Write these in `sql/validation/` and run them from PyTest. Each should return zero rows.

1. Expenses with no matching user.
2. Expenses with no approval row.
3. `pending` approvals that have a reviewer or review date.
4. `approved`/`denied` approvals missing a reviewer or review date, or reviewed by a non-manager.
5. Approvals whose `status` or `review_date` breaks the shared data contract (8.3).

### 9.4 JUnit 5 and Mockito requirements

Use only these features: `@Test`, `@BeforeEach`, `@AfterEach`, `@DisplayName`, `@Tag`, `assertEquals`, `assertTrue`, `assertThrows`, `@ParameterizedTest` with `@CsvSource` and `@CsvFileSource`; Mockito `mock`, `when(...).thenReturn(...)`, `thenThrow(...)`, `verify`, `never()`.

- Tests in `src/test/java`, run with `mvn test`.
- A temporary database created in `@BeforeEach` and removed in `@AfterEach` for integration tests.
- At least 3 parameterized tests; at least 1 reads `shared-test-data/validation_cases.csv` with `@CsvFileSource`.
- At least 3 Mockito tests, for example: a mocked DAO, a forced `SQLException` that becomes `DatabaseException`, and `verify(..., never())` to show nothing is saved after an authorization failure.
- Each custom exception is checked with `assertThrows` at least once.
- Tags: `smoke`, `negative`, `boundary`, `integration`.
- `@DisplayName` lists what the test covers, for example `"Covers: FR-M2, VR-05"`.
- Surefire HTML report from the final run saved in `docs/evidence/`.

### 9.5 Shared validation test data

Both apps check expense IDs (VR-08), menu choices (VR-09), and empty login input (FR-A1). Put these cases in **one** file, `shared-test-data/validation_cases.csv`, with the columns `field,input,expected` (for example `expense_id,0,false`), and run it from both test suites. Both must pass with the same file.

### 9.6 Cross-app test cases (manual)

These check that the two apps work together through the database. Run them with both apps open, in both test cycles.

| ID | Scenario | Expected |
|----|----------|----------|
| XW-01 | Employee submits; manager approves with a comment; employee views history | Status `approved`, reviewer name, review date, and comment shown correctly |
| XW-02 | Employee submits; manager denies with a comment | History shows `denied` and the exact comment |
| XW-03 | Employee opens a pending expense for editing; manager decides it; employee saves the edit | Edit refused: `Expense is no longer pending.` |
| XW-04 | Manager lists pending; employee deletes one; manager tries to decide it | Clear error; nothing changes |
| XW-05 | Employee submits boundary values (0.01, 10000.00, 200-character description, date exactly 90 days ago) | Manager App shows exactly the same values |
| XW-06 | Several expenses submitted and decided | Manager report totals match the employee's own totals and a SQL query |

### 9.7 Exploratory testing

- Run **2 exploratory sessions** of about 30 minutes per team: one on the Employee App and one on the Manager App (yours or another team's, during the peer bug bash).
- Before each session, write a one-line charter, for example *"Explore editing expenses with unusual input to find validation gaps."*
- During the session, note what you tried, what you found, and ideas for new test cases.
- Record sessions in `docs/exploratory-notes.md`. Log defects in Jira and turn good ideas into designed test cases.

### 9.8 AI-assisted test design

You may use an AI assistant to suggest test ideas and to draft tests. You are responsible for every test you submit.

- **Design first.** Write your own test cases for a requirement, then ask the AI what you missed.
- **Check every suggestion against this document**: the requirement, the validation rule, and the exact message. AI tools often suggest expected results that match what the code does rather than what the requirement says.
- **Mark AI-assisted test cases** with Source = `AI-assisted` (Appendix C).
- **Keep a review log** in `docs/ai-test-review.md` with at least **10** AI suggestions: the suggestion, the requirement ID, your decision (kept, changed, or rejected), and the reason. At least 3 must be changed or rejected, with reasons.
- **AI-drafted automated tests are allowed** if you can explain them in Q&A. Tests that only check that no error happened, or that repeat the code's own logic, do not count toward the minimums.
- Share only this document and the project's sample data with AI tools; never real passwords or personal data.

### 9.9 Test documents

1. **Test plan** (short): scope, approach for each level, entry and exit criteria, main risks, and the smoke subset.
2. **Designed test cases**: with technique, automation status, source, and results for manual runs (Appendix C).
3. **RTM**: requirement → designed test case → automated test → defect.
4. **Defect log**: see 9.10.
5. **Test summary report**: results, defects by severity and status, requirement coverage, known issues, and a go/no-go recommendation.
6. **Exploratory notes**: see 9.7.
7. **AI test review log**: see 9.8.

### 9.10 Defects

- Log defects in Jira with summary, steps, expected, actual, severity, priority, and related requirement.
- At least **6 defects** in total, at least **2** found in another team's app during a peer bug bash.
- Take at least one defect through the full cycle: new → fixed → retested → closed.

### 9.11 Test effectiveness check

Put **2 small bugs** on purpose in a scratch branch, one in each app (for example change `<=` to `<` in the amount check). Record which test failed, or add a test if none did. Revert with Git. Record results in `docs/test-effectiveness.md`.

### 9.12 Exit criteria

- Every Must requirement has at least one designed test case and one automated test, and is in the RTM.
- All automated tests pass on a clean clone (tests failing because of an open defect may be skipped with the Jira ID as the reason).
- No open Critical or High defects.
- Two test cycles recorded: cycle 1 runs all manual and cross-app cases; cycle 2 reruns failed cases, the cross-app cases, and both automated suites.

---

## 10. Engineering Practices

| Area | Requirement |
|------|-------------|
| Git | Shared remote repository. A feature branch per Jira item, merged by pull request reviewed by your partner. Commit messages start with the Jira key. |
| Teamwork | Both members write code **and** tests in **both** languages. |
| Jira | Stories from Section 5, tasks for work, bugs for defects. |
| Code | Follow Section 4. Clear names and short comments on public functions and methods. |
| README | How to set `EM_DB_PATH`, create the database, run each app, run each test suite, and produce the reports. |
| Dependencies | `requirements.txt` (PyTest, pytest-html) and `pom.xml` (JUnit 5, Mockito, sqlite-jdbc, Surefire) kept up to date. |

---

## 11. Suggested Order of Work

Build and test in small steps. Each milestone ends with working code and tests merged to `main`.

| Milestone | Build | Test |
|-----------|-------|------|
| 1. Setup | Repository, schema and seed scripts, login in both apps | First version of the test plan; first PyTest unit tests for login |
| 2. Submit and view | FR-E1, FR-E2, Python validators | PyTest unit tests for validators; first designed test cases |
| 3. Review | FR-M1, FR-M2, Java validators | First JUnit unit tests (Appendix B); XW-01 and XW-02 run manually; first AI review of your test cases (9.8) |
| 4. Edit, delete, history, reports | FR-E3–E5, FR-M3 (FR-M4 if time) | Integration tests in both apps; Mockito tests; SQL queries; test cycle 1; exploratory sessions and peer bug bash |
| 5. Finish | Fix defects | Test cycle 2, test effectiveness check, AI review log complete, reports, RTM, test summary, demo |

---

## 12. Deliverables

| # | Deliverable | Location |
|---|-------------|----------|
| 1 | Employee App (Python) | `employee-app-python/` |
| 2 | Manager App (Java) | `manager-app-java/` |
| 3 | Schema, seed data, and validation queries | `sql/` |
| 4 | PyTest suite and JUnit suite, with shared test data | `employee-app-python/tests/`, `manager-app-java/src/test/`, `shared-test-data/` |
| 5 | HTML test reports (PyTest and Surefire) from the final run | `docs/evidence/` |
| 6 | Test plan, designed test cases with results (2 cycles), RTM | `docs/` |
| 7 | Defect log (Jira export or table) | `docs/defects.md` |
| 8 | Test effectiveness check | `docs/test-effectiveness.md` |
| 9 | Exploratory notes and AI test review log | `docs/exploratory-notes.md`, `docs/ai-test-review.md` |
| 10 | Test summary report | `docs/test-summary.md` |
| 11 | Demo (15 minutes per team: both apps, test runs, reports, defects) and individual Q&A | Live |

---

## 13. Definition of Done

A feature is done when it works as specified, its validation and messages match this document, it has at least one positive and one negative automated test, it is reviewed and merged by pull request, its Jira item is closed, and the RTM is updated.

---

## 14. Evaluation Criteria

Testing and quality work account for about 55 of the 100 points.

| Area | Points | What meets expectations |
|------|--------|-------------------------|
| Functional completeness | 15 | All Must requirements work in both apps; validation rules are enforced; messages are clear |
| Code quality | 10 | Layered design in both languages; custom exceptions; logging; readable code |
| Database and SQL | 10 | Schema with constraints; shared data contract followed; validation queries correct and automated |
| Test design and documentation | 20 | Test plan, at least 30 designed test cases including cross-app cases, complete RTM, exploratory notes, and an AI review log with clear reasons |
| Test automation – PyTest | 12 | Minimums in 9.1 and 9.2 met; meaningful assertions; fixtures, mocks, and parametrization used well |
| Test automation – JUnit 5 and Mockito | 13 | Minimums in 9.1 and 9.4 met; meaningful assertions; parameterized and Mockito tests used well |
| Defects and execution evidence | 5 | Clear defects through the lifecycle; two test cycles recorded; effectiveness check done |
| Git and teamwork | 5 | Branches, pull requests, reviews, and balanced work in both languages |
| Demo, test summary, and Q&A | 10 | Clear demo, honest summary, and each member can explain their code and tests |

---

## 15. Stretch Goals (optional)

Stretch goals are not required for full marks, do not count toward the minimums in Section 9, and are worth **up to 5 bonus points** outside the 100.

| ID | Stretch goal | Covers |
|----|--------------|--------|
| SG-1 | **Snapshot contract tests.** Create small SQL snapshot files in `shared-test-data/contract/` (for example `state_pending.sql`, `state_decided.sql`). The app that writes the data checks its rows match the snapshot; the app that reads the data loads the snapshot and checks it displays correctly. Do this in both PyTest and JUnit. | XW-01, XW-02, XW-05 |
| SG-2 | **Automated cross-app test.** A PyTest test submits through the Python services, runs the packaged Manager App with `subprocess` and scripted input against a temporary database, then checks the result. Tag it `e2e` and give each run a timeout. | XW-01, XW-03 |
| SG-3 | **Date-range report and CSV export** (if not already done), with tests. | FR-M3, FR-M4 |

---

## Appendix A: Database Helpers (starter)

**Python**

```python
# employee_app/db.py
import os
import sqlite3
from contextlib import contextmanager


def db_path():
    path = os.environ.get("EM_DB_PATH")
    if not path:
        raise RuntimeError("EM_DB_PATH is not set.")
    return path


@contextmanager
def get_connection(path=None):
    conn = sqlite3.connect(path or db_path(), timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
```

**Java**

```java
// manager-app-java/src/main/java/.../db/Database.java
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import org.sqlite.SQLiteConfig;

public final class Database {
    public static Connection connect(String path) throws SQLException {
        SQLiteConfig config = new SQLiteConfig();
        config.enforceForeignKeys(true);
        config.setBusyTimeout(5000);
        return DriverManager.getConnection("jdbc:sqlite:" + path, config.toProperties());
    }

    public static String dbPath() {
        String path = System.getenv("EM_DB_PATH");
        if (path == null || path.isBlank()) {
            throw new IllegalStateException("EM_DB_PATH is not set.");
        }
        return path;
    }
}
// Usage: try (Connection conn = Database.connect(Database.dbPath())) { ... }
```

Tests pass the path of a temporary database instead of using `EM_DB_PATH`.

---

## Appendix B: JUnit 5 and Mockito Starter

**`pom.xml` dependencies** (use current stable versions)

```xml
<dependencies>
  <dependency>
    <groupId>org.xerial</groupId><artifactId>sqlite-jdbc</artifactId><version>3.46.1.3</version>
  </dependency>
  <dependency>
    <groupId>org.junit.jupiter</groupId><artifactId>junit-jupiter</artifactId>
    <version>5.11.3</version><scope>test</scope>
  </dependency>
  <dependency>
    <groupId>org.mockito</groupId><artifactId>mockito-core</artifactId>
    <version>5.14.2</version><scope>test</scope>
  </dependency>
</dependencies>
<!-- Add maven-surefire-plugin for tests and maven-surefire-report-plugin for the HTML report -->
```

**Example tests**

```java
class CommentValidatorTest {

    @Test
    @DisplayName("Covers: VR-05 – valid denial comment")
    void acceptsValidDenialComment() {
        assertTrue(CommentValidator.isValidDenial("Missing receipt"));
    }

    @ParameterizedTest
    @CsvSource({"'', false", "abcd, false", "abcde, true"})
    @DisplayName("Covers: VR-05 – denial comment boundaries")
    void denialCommentBoundaries(String comment, boolean expected) {
        assertEquals(expected, CommentValidator.isValidDenial(comment));
    }

    @ParameterizedTest
    @CsvFileSource(resources = "/validation_cases.csv", numLinesToSkip = 1)
    @DisplayName("Covers: VR-08 – shared expense ID cases")
    void expenseIdCases(String field, String input, boolean expected) {
        if (field.equals("expense_id")) {
            assertEquals(expected, InputValidator.isValidExpenseId(input));
        }
    }

    @Test
    @Tag("negative")
    @DisplayName("Covers: FR-M2 – deciding a non-pending expense")
    void decidingDecidedExpenseThrows() {
        ApprovalDao dao = mock(ApprovalDao.class);
        when(dao.findStatus(7)).thenReturn("approved");
        User manager = new User(1, "mgr_asha", "manager");
        ApprovalService service = new ApprovalService(dao, Clock.systemDefaultZone());

        assertThrows(InvalidStateException.class, () -> service.approve(manager, 7, "OK"));
        verify(dao, never()).saveDecision(anyInt(), anyString(), anyInt(), anyString(), any());
    }
}
```

Copy `shared-test-data/validation_cases.csv` to `src/test/resources/` (or configure Maven to include the folder) so `@CsvFileSource` can find it.

---

## Appendix C: Template Fields

**Test case:** ID, requirement IDs, title, technique, type (positive/negative), source (own / AI-assisted), automation (test name or manual), preconditions, steps, test data, expected result, actual result, status (pass/fail/blocked), defect ID, cycle, executed by, date.

**AI review log:** suggestion, requirement ID, decision (kept / changed / rejected), reason, resulting test case ID.

**Defect:** ID, summary, requirement and test case, steps to reproduce, expected, actual, severity, priority, environment (OS, Python version, Java version, commit), evidence, status, reporter, assignee, retest result.
