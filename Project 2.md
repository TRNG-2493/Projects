# Project Requirements Document: Revature Expense Manager

**Project 2 – Test Automation Framework**

---

## 1. Overview

**Revature Expense Manager** continues as an expense tracking system for small teams or organizations. Employees submit and manage expenses; managers review, approve, or deny them and produce reports. In this project the system gains a web front end and a programmable interface, and the testing grows into a full automation framework.

The project has three parts:

- A **REST API** built with **FastAPI or Flask**, placed over the existing core package (validators, services, database layer, ingestion, logging).
- A **web GUI** built with **HTML, CSS, and JavaScript** for two roles, Employee and Manager. It replaces the console apps.
- A **test automation framework** that checks the system through the GUI, the API, behavior-driven scenarios, accessibility checks, and an automated pipeline, together with the existing core tests.

The business rules, data model, and database choice (MySQL or SQLite) are unchanged. This is a **Quality Engineering and Automation** project: you build the system *and* prove it works, at several levels, automatically.

---

## 2. Project Context and Scope

### 2.1 Technologies used

| Technology | Used for |
|------------|----------|
| Python 3.x and **FastAPI or Flask** | REST API and the existing core package |
| HTML, CSS, JavaScript (no front-end frameworks) | Web GUI; the GUI calls the API with `fetch` |
| MySQL or SQLite | Shared persistence (team's choice, see Section 8) |
| PyTest | Unit, integration, SQL validation, API, and Playwright/Selenium test runs; fixtures, parametrization, markers, mocking, HTML reports |
| **Playwright (Python)** | Main end-to-end UI suite with the Page Object Model and data-driven tests |
| **Selenium WebDriver (Java)** | A defined subset of UI scenarios with the Page Object Model and explicit waits |
| **Cypress (JavaScript)** | A small set of scenarios ported from the Playwright suite, including a visual check |
| **Cucumber-JVM (Java, JUnit, Maven) with Selenium in Java** | BDD acceptance layer: Gherkin features, step definitions, tags, report |
| **Postman** and **Python Requests with PyTest** | API exploration, collection, and automated API tests |


### 2.2 Out of scope

- Front-end frameworks (React, Angular, Vue), CSS frameworks, and single-page-application tooling.
- ORMs, containers and orchestration, other CI systems, and load-testing tools.
- Password hashing, HTTPS/TLS, and production security hardening.
- Expense reversal after a decision, multi-level approvals, receipts, currencies, and notifications.
- Testing of AI or MCP components.

---

## 3. Learning Objectives

By the end of the project you can:

1. Design a layered application (GUI, API, services, database) that is easy to test at every level.
2. Specify and verify a REST API: methods, status codes, error format, authentication, and authorization.
3. Build a UI automation framework with the Page Object Model, data-driven tests, and reliable waiting, in more than one tool, and explain the trade-offs.
4. Write behavior-driven scenarios from user stories and automate them with Cucumber.
5. Test and report accessibility problems on a real GUI.
6. Automate API tests with Requests and PyTest, including data-driven, isolated, and mocked tests.
7. Build a GitLab CI/CD pipeline that runs the suites and publishes reports and failure evidence.
8. Choose the right test level for each check, and keep a requirement-to-test trace.

---

## 4. System Architecture and Design Guidance

### 4.1 Components

```
Browser (web GUI) ──> REST API (api/) ──> Services (core package) ──> Database
                          │                                           ├─ users
   Test suites ───────────┘                                           ├─ categories
   (UI, API, BDD, a11y)                                               ├─ expenses
                                                                      ├─ approvals
                                                                      └─ auth_tokens
```

The GUI contains presentation logic only. Every business rule is enforced in the services, so it is tested at the service, API, and UI levels without being re-implemented in JavaScript. Client-side checks only give early feedback; the server is the source of truth.

### 4.2 Suggested repository layout

```
expense-manager/
├── README.md  requirements.txt  pytest.ini  .gitignore  .gitlab-ci.yml
├── expense_manager/            # core package (validators, services, db, ingestion, logging)
├── api/                        # FastAPI or Flask app: main, routers, schemas, auth, error handlers
├── web/                        # HTML, CSS, JavaScript GUI (static files)
├── sql/  sqlite/  mysql/  validation/
├── data/                       # seed and test data files
├── scripts/                    # reset script: restores the database to the seed data
├── tests/
│   ├── conftest.py
│   ├── unit/  integration/  sql/
│   ├── api/                    # Requests + PyTest
│   ├── ui_playwright/          # page objects, tests, JSON test data
│   ├── ui_selenium/            # page objects, tests
│   └── data/                   # parametrization files
├── postman/                    # collection and environment (no secrets)
├── cypress/                    # tests, cypress.config.js, package.json
├── bdd/                        # Maven project: pom.xml, features, step definitions
├── docs/                       # test documents and evidence
└── reports/                    # generated reports (not committed)
```

### 4.3 Design-for-testability rules

- Every interactive element and every message area in the GUI has a stable `data-testid` attribute (for example `login-username`, `expense-amount`, `expense-row`, `toast-message`). Tests use these before CSS or XPath locators.
- The base URL, database settings, and test credentials come from configuration (environment variables), never from test code.
- Time is read through one function in one module (for example `now()`), so token expiry and login lockout can be tested by mocking the clock.
- Services take a database connection and the acting user as parameters, as in the existing core package.
- Messages shown to users are defined once and reused, so tests can assert exact text.

---

## 5. User Stories

User stories describe the web application. Story IDs continue from the existing Expense Manager.

### 5.1 Employee

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-E1 | As an employee, I want to sign in on a web page with my credentials so that I can securely access my expenses. | Must | FR-A1–A4, API-A1, UI-1 |
| US-E2 | As an employee, I want to submit a new expense with amount, category, description, and date so that I can request reimbursement. | Must | FR-E1, API-E1, UI-3 |
| US-E3 | As an employee, I want to see my expenses and their status so that I know whether they are pending, approved, or denied. | Must | FR-E2, API-E2, UI-2 |
| US-E4 | As an employee, I want to edit or delete expenses that are still pending so that I can correct mistakes before review. | Must | FR-E3, FR-E4, API-E4, API-E5, UI-3, UI-5 |
| US-E5 | As an employee, I want to see the history of approved and denied expenses, including manager comments. | Must | FR-E5, API-E6, UI-4 |
| US-E6 | As an employee, I want clear messages next to the field I got wrong so that I can fix mistakes without retyping everything. | Must | UI-6, API-X3 |
| US-E7 | As an employee, I want other employees to be unable to see or change my expenses so that my data stays private. | Must | FR-A4, API-X5 |

### 5.2 Manager

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-M1 | As a manager, I want to sign in securely so that I can manage employee expenses. | Must | FR-A1–A4, API-A1, UI-1 |
| US-M2 | As a manager, I want to see all pending expenses so that I can review them efficiently. | Must | FR-M1, API-M1, UI-7 |
| US-M3 | As a manager, I want to approve or deny an expense with a comment so that employees understand the decision. | Must | FR-M2, API-M2, UI-8 |
| US-M4 | As a manager, I want reports by employee, category, or date so that I can analyze spending. | Must | FR-M3, API-M3, UI-9 |
| US-M5 | As a manager, I want to download a report as a CSV file so that I can share it. | Should | FR-M4, API-M4, UI-9 |
| US-M6 | As a manager, I want to be prevented from deciding an expense that was already decided or deleted so that decisions stay consistent. | Must | FR-M2, FR-S2, API-X2 |
| US-M7 | As a manager, I want approval, denial, and reporting to be available only to manager accounts so that employees cannot alter decisions or see company-wide data. | Must | FR-A2, FR-A4, API-X5 |

### 5.3 Shared and system

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-S1 | As a tester, I want to load users and expenses from CSV/JSON files, with bad rows rejected and reported, so that I can create repeatable test data. | Must | FR-S3 |
| US-S2 | As a support engineer, I want key events and errors written to a log so that I can investigate problems. | Must | FR-S4, FR-S5 |
| US-S3 | As a tester or integrator, I want a documented REST API with consistent responses and errors so that I can verify and automate the system without the GUI. | Must | API-X1–X7 |
| US-S4 | As a user who relies on a keyboard or screen reader, I want every page and form to be usable without a mouse so that I can manage expenses independently. | Must | ACC-1–ACC-6 |
| US-S5 | As a team, we want automated tests to run on every push and publish their reports so that regressions are found quickly. | Must | CI-1–CI-7 |
| US-S6 | As a user, I want my session to end when I sign out or after inactivity so that my account is not left open. | Must | API-A2, API-X4, UI-1 |

---

## 6. Functional Requirements and Acceptance Criteria

Priorities use MoSCoW. Every requirement ID must appear in your Requirements Traceability Matrix (RTM).

### 6.1 Business requirements (FR)

These requirements describe what the system does, whichever way it is reached. Sections 6.2 and 6.3 define how the API and the GUI expose them.

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| FR-A1 | Users sign in with username and password. Username is trimmed and case-sensitive; password is not trimmed. | Valid credentials give access to the role's pages and show the user's full name. Wrong password and unknown user give the same message: `Invalid username or password.` Empty fields are rejected with a validation message. | Must |
| FR-A2 | Each role can use only its own functions. | Employees can use employee functions only; managers can use manager functions only. Direct access to another role's page or endpoint is refused (403 from the API; an access message in the GUI). | Must |
| FR-A3 | Three consecutive failed sign-ins for the same username lock sign-in for that username for 5 minutes. | The third failure is reported as a failure; the next attempt, even with the correct password, is refused with the locked response until 5 minutes pass. A successful sign-in resets the counter. The counter may be held in memory and resets when the application restarts. | Must |
| FR-A4 | Authorization is enforced in the service layer, not only in the API or GUI. | A service called for another employee's expense raises `AuthorizationError`; a non-manager calling approve/deny/report raises `AuthorizationError`. | Must |
| FR-E1 | Employees submit an expense: amount, category, description, and date (default today). | Valid data creates one `expenses` row and one `approvals` row with status `pending` **in one transaction**. If the second insert fails, neither row is saved. Invalid fields are reported per field (VR-03 to VR-06). | Must |
| FR-E2 | Employees view their own expenses, optionally filtered by status (all, pending, approved, denied). | Shows ID, date, category, amount, status, and description. Sorted by date newest first, then ID descending. Only the user's own expenses appear. Empty result shows `No expenses found.` | Must |
| FR-E3 | Employees edit their own **pending** expenses. | Same validation as submit. A non-existent expense is not found; someone else's expense is forbidden; a non-pending expense is refused with `Expense is no longer pending.` (also when the status changed after the page was loaded). | Must |
| FR-E4 | Employees delete their own **pending** expenses after confirming. | Cancelling the confirmation deletes nothing. Confirming removes the expense and its approval row together. Same ownership and status checks as FR-E3. | Must |
| FR-E5 | Employees view the history of their approved and denied expenses. | Shows status, reviewer full name, review date, and comment (`(no comment)` if empty). Pending expenses are excluded. Sorted by review date newest first. Empty result shows a clear message. | Must |
| FR-M1 | Managers list all pending expenses from all employees. | Shows ID, employee full name, date, category, amount, and description, oldest submission first. Empty result shows `No pending expenses.` | Must |
| FR-M2 | Managers approve or deny a pending expense with a comment. | Sets `status`, `reviewer_id`, `review_date` (today), and `comment` in one update. Denial requires a comment of 5–200 characters; an approval comment is optional, 0–200 (VR-07/08). Only `pending` expenses can be decided and a decision is final. Deciding an already-decided, deleted, or non-existent expense is refused with a clear message. | Must |
| FR-M3 | Managers run reports by employee, by category, or by date range. | Each row shows group name, expense count, total submitted, count pending/approved/denied, and total approved. Amounts are rounded to 2 decimals. A date range is inclusive and needs start ≤ end (VR-09); the date-range report groups by expense date. No data shows `No data for the selected criteria.` | Must |
| FR-M4 | Managers download the displayed report as CSV. | The file has a header row and 2-decimal amounts, and its name includes the report type and a timestamp. A failure shows a friendly message and the report stays on screen. | Should |
| FR-S1 | The schema is created from `sql/<engine>/schema.sql` for the team's chosen engine. | Setup works on a fresh, empty database and can be re-run without duplicating seed data. All constraints are enforced by the database, not only by Python. | Must |
| FR-S2 | The expense lifecycle is enforced. | Allowed: submit → `pending`; edit and delete while `pending`; `pending` → `approved`; `pending` → `denied`. Not allowed: any edit, delete, or decision on an `approved` or `denied` expense. | Must |
| FR-S3 | A data ingestion tool loads users and expenses from CSV and/or JSON. | Each row is validated with the same validators as the API. Invalid and duplicate rows are skipped and written to a rejects file with row number and reason. A summary (loaded / rejected / duplicates) is printed and logged. A missing, empty, or malformed file raises `DataFileError` and loads nothing partially. | Must |
| FR-S4 | The application logs to `logs/expense_manager.log` using Python `logging`. | Each entry has timestamp, level, module, and message. INFO for sign-in success and failure (username only), expense submit/edit/delete, decisions, API requests (method, path, status, duration), and ingestion summaries. ERROR for exceptions with the traceback. **Passwords and tokens never appear in logs.** | Must |
| FR-S5 | Errors are handled gracefully. | Expected failures return the standard error response (API-X3) and a friendly message in the GUI. Unexpected errors return a generic 500 response without internal details and are logged with the traceback. An unreachable database returns 503 and the GUI shows a clear banner. | Must |

### 6.2 REST API requirements (API)

#### Cross-cutting requirements

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| API-X1 | All endpoints live under `/api/v1` and exchange JSON, except the CSV download. | Requests and responses use `application/json`; the CSV export uses `text/csv`. | Must |
| API-X2 | Status codes are used consistently. | 200 OK, 201 Created, 204 No Content; 401 not authenticated; 403 not allowed; 404 not found; 409 state conflict (for example not pending); 422 validation error; 423 account locked; 500 unexpected error; 503 database unavailable. | Must |
| API-X3 | All errors use one response format. | `{"error": {"code": "...", "message": "...", "fields": [{"field": "amount", "message": "..."}]}}`. Codes: `VALIDATION_ERROR`, `AUTHENTICATION_ERROR`, `AUTHORIZATION_ERROR`, `NOT_FOUND`, `INVALID_STATE`, `ACCOUNT_LOCKED`, `INTERNAL_ERROR`, `SERVICE_UNAVAILABLE`. `fields` appears only for validation errors. The framework's default validation response is replaced by this format. | Must |
| API-X4 | Protected endpoints use a bearer token. | Requests send `Authorization: Bearer <token>`. A missing, malformed, unknown, expired, or signed-out token gives 401. Tokens expire 30 minutes after creation. | Must |
| API-X5 | Roles are enforced on every protected endpoint. | A valid token with the wrong role gives 403. Accessing another employee's expense gives 403; a non-existent expense gives 404. | Must |
| API-X6 | The API is documented. | The documentation lists every endpoint with its parameters and responses and can be imported into Postman. FastAPI provides this at `/docs` and as an OpenAPI file; Flask teams provide an OpenAPI file or an equivalent document. | Should |
| API-X7 | The API applies exactly the validation rules in Section 7 and returns the same messages as the GUI. | Boundary values behave as defined in Section 7 whether the request comes from the GUI or directly. | Must |

#### Endpoints

| ID | Method and path | Role | Description | Success | Errors |
|----|-----------------|------|-------------|---------|--------|
| API-A1 | `POST /auth/login` | Public | Body `{username, password}`. Returns `{token, role, full_name, expires_at}`. | 200 | 401, 422, 423 |
| API-A2 | `POST /auth/logout` | Any | Invalidates the current token. | 204 | 401 |
| API-C1 | `GET /categories` | Any | Lists categories `{id, name}`. | 200 | 401 |
| API-E1 | `POST /expenses` | Employee | Body `{amount, category_id, description, expense_date}`. Creates a pending expense. | 201 | 401, 403, 422 |
| API-E2 | `GET /expenses?status=` | Employee | Own expenses, optional `status` filter (`pending`, `approved`, `denied`). | 200 | 401, 403, 422 |
| API-E3 | `GET /expenses/{id}` | Employee | One own expense with its approval details. | 200 | 401, 403, 404 |
| API-E4 | `PUT /expenses/{id}` | Employee | Replaces `amount`, `category_id`, `description`, `expense_date` of an own pending expense. | 200 | 401, 403, 404, 409, 422 |
| API-E5 | `DELETE /expenses/{id}` | Employee | Deletes an own pending expense. | 204 | 401, 403, 404, 409 |
| API-E6 | `GET /history` | Employee | Own approved and denied expenses, newest review first. | 200 | 401, 403 |
| API-M1 | `GET /manager/expenses/pending` | Manager | All pending expenses, oldest first, with employee name. | 200 | 401, 403 |
| API-M2 | `POST /manager/expenses/{id}/decision` | Manager | Body `{decision: "approved" or "denied", comment}`. | 200 | 401, 403, 404, 409, 422 |
| API-M3 | `GET /manager/reports/{type}?start=&end=` | Manager | `type` is `employee`, `category`, or `date-range`. `start` and `end` are required for `date-range`. | 200 | 401, 403, 422 |
| API-M4 | `GET /manager/reports/{type}/export?start=&end=` | Manager | Same parameters as API-M3; returns the report as a CSV download. | 200 | 401, 403, 422 |
| API-S1 | `GET /health` | Public | Returns `{"status": "ok", "database": "up"}`, or 503 when the database is unreachable. | 200 | 503 |
| API-S2 | `POST /test/reset` | Test mode only (stretch) | Resets the database to the seed data. | 204 | 404 when test mode is off |
| API-S3 | `POST /test/fault` | Test mode only (stretch) | Body `{"mode": "none" or "database_down"}`. While `database_down` is set, API requests return 503. | 204 | 404 when test mode is off |

API-S2 and API-S3 are stretch goals (Could, see Section 15). **Test mode** means the application was started with the environment variable `EM_TEST_MODE=true`; only then are these endpoints registered. Otherwise they do not exist and return 404.

An **expense** in a response contains: `id`, `employee` (`id`, `full_name`), `category` (`id`, `name`), `amount`, `description`, `expense_date`, `created_at`, and `approval` (`status`, `reviewer` (`id`, `full_name`) or null, `comment`, `review_date`).

### 6.3 GUI requirements (UI)

The GUI is a set of static pages served with the application. It stores the token in `sessionStorage` and calls the API with `fetch`.

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| UI-1 | Sign-in, sign-out, and session handling. | The sign-in page has username and password fields and a submit button. Success opens the employee or manager home by role. Failure shows the server message in an alert area, with fields still filled in (password cleared). Every page has a Sign out link. Opening a protected page without a token redirects to sign-in. A 401 from the API during use redirects to sign-in with `Your session has expired.` | Must |
| UI-2 | Employee expense list page. | A table of own expenses (ID, date, category, amount, status, description) and a status filter dropdown. Pending rows show Edit and Delete actions; others do not. Empty state shows `No expenses found.` | Must |
| UI-3 | Expense form (new and edit). | Fields: amount, category dropdown, description, and a date input defaulting to today. The same form is used to edit; it opens with current values. Success returns to the list with a confirmation message. | Must |
| UI-4 | Employee history page. | A table of approved and denied expenses with status, reviewer, review date, and comment. | Must |
| UI-5 | Delete confirmation. | Delete asks for confirmation with the browser's confirmation dialog. Cancel keeps the expense; confirm removes the row and shows a confirmation message. | Must |
| UI-6 | Field validation and errors. | Forms check the Section 7 rules before sending and show a message next to the field. Messages returned by the API for fields are shown the same way. Error areas have `role="alert"`. | Must |
| UI-7 | Manager pending page. | A table of all pending expenses (ID, employee, date, category, amount, description) with a Review button on each row. Empty state shows `No pending expenses.` | Must |
| UI-8 | Decision dialog. | Review opens a modal with the expense details, Approve and Deny radio buttons, a comment text area, and Submit and Cancel buttons. A denial without a valid comment is blocked with a field message. After a successful decision the row disappears and a confirmation message is shown. Escape closes the dialog. | Must |
| UI-9 | Manager reports page. | A report type dropdown; start and end date inputs appear only for the date-range type; a Run button; a results table with a totals row; and an Export CSV button that downloads the file. Empty state shows `No data for the selected criteria.` | Must |
| UI-10 | Loading, empty, and error states. | A loading indicator is shown while data loads. When the API returns 503 or cannot be reached, a banner shows `The service is unavailable. Please try again.` Pages never show raw error text or stack traces. | Must |

### 6.4 Accessibility requirements (ACC)

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| ACC-1 | Every form control has a visible label that is programmatically associated with it. | Each input, select, and text area has a `label` (or equivalent); scanner reports no missing-label violations. | Must |
| ACC-2 | All functions work with the keyboard alone. | Sign-in, submit, edit, delete, review, report, and export can be completed with Tab, Shift+Tab, Enter, Space, and Escape. Tab order follows reading order and the focused element is visibly indicated. | Must |
| ACC-3 | The decision dialog manages focus. | Focus moves into the dialog on open, stays inside it while open, and returns to the Review button on close. | Must |
| ACC-4 | Errors and confirmations are announced and not conveyed by color alone. | Messages use `role="alert"` (errors) or a live region (confirmations) and include text, not only color. | Must |
| ACC-5 | Pages have a clear structure. | Each page has a `lang` attribute, a unique `title`, one main heading, landmark regions, and tables with header cells. | Must |
| ACC-6 | Text has sufficient contrast. | Normal text has at least 4.5:1 contrast against its background. | Could |

---

## 7. Business and Validation Rules

These rules are the source for your boundary, partition, and decision-table tests. The API enforces them exactly as written; the GUI repeats them for early feedback.

| ID | Field | Rule | Valid examples | Invalid examples |
|----|-------|------|----------------|------------------|
| VR-01 | Username | 3–20 characters; letters, digits, underscore only | `emp_ravi`, `abc` | `ab`, `has space`, 21 characters |
| VR-02 | Password | 8–32 characters (enforced on import; at sign-in only non-empty is checked) | `Passw0rd!` | `short`, 33 characters |
| VR-03 | Amount | Number greater than 0 and at most 10,000.00 with at most 2 decimals. Digits and one decimal point only; no currency symbol, comma, sign, or exponent. Surrounding spaces are trimmed. In JSON the amount may be a number or a string. | `0.01`, `10000`, `10000.00`, `12.5` | `0`, `-5`, `10000.01`, `0.001`, `$50`, `1,000`, `1e3`, `nan`, `inf`, `abc`, empty |
| VR-04 | Description | After trimming, 1–200 characters. Any Unicode allowed. | 1 char, 200 chars | empty, spaces only, 201 chars |
| VR-05 | Category | Must be the ID of an existing category | an ID returned by `/categories` | `0`, a non-existent ID, `abc`, empty |
| VR-06 | Expense date | `YYYY-MM-DD`, a real calendar date, not after today, not earlier than 90 days before today. Exactly 90 days ago is valid; 91 is not. | today, today − 90 days | `2026-02-30`, `12-10-2026`, tomorrow, today − 91 days |
| VR-07 | Denial comment | Required; 5–200 characters after trimming | `Missing receipt` | empty, 4 characters, 201 characters |
| VR-08 | Approval comment | Optional; 0–200 characters | empty, `OK` | 201 characters |
| VR-09 | Report date range | Both dates valid `YYYY-MM-DD` (calendar check only; the 90-day and future rules do not apply); start ≤ end | same-day range | start after end, bad format, one date missing |
| VR-10 | Expense ID (path parameter) | Positive whole number | `7` | `0`, `-1`, `1.5`, `abc` |
| VR-11 | Decision | Exactly `approved` or `denied` | `approved` | `pending`, `Approved`, empty |
| VR-12 | Status filter | One of `pending`, `approved`, `denied`, or absent | `pending` | `done`, empty string |

---

## 8. Data Model

### 8.1 Database engine

Associates can choose either **MySQL** or **SQLite** for the shared database. Each team picks one engine and uses it for the whole project. Business rules, acceptance criteria, and test requirements are identical for both.

- All engine-specific code lives in `expense_manager/db.py` and `sql/<engine>/`. The API and the services never import a database driver directly.
- SQL is written with `?` placeholders and adapted for MySQL in `db.py`. Queries are always parameterized.
- Connection settings and credentials come from environment variables (locally) or CI/CD variables (in the pipeline). They are never committed or logged.
- MySQL teams use a separate **test** database. SQLite teams use a temporary or in-memory database for tests.
- SQLite does not enforce foreign keys unless `PRAGMA foreign_keys = ON` is run on every connection; a test must prove that foreign keys and CHECK constraints are enforced on the chosen engine (CHECK constraints need MySQL 8.0.16 or later).

### 8.2 Schema

Types are shown generically; use the equivalents for the chosen engine in `sql/<engine>/schema.sql` (for example `INT AUTO_INCREMENT` and `VARCHAR(n)` on MySQL).

| Table | Columns | Constraints |
|-------|---------|-------------|
| `users` | `id`, `username`, `password`, `role`, `full_name` | `id` primary key; `username` unique, not null; `role` in (`employee`, `manager`); all columns not null. Passwords are stored as plain text for this exercise only. |
| `categories` | `id`, `name` | `id` primary key; `name` unique, not null. Seeded with: Travel, Meals, Lodging, Office Supplies, Training, Other. |
| `expenses` | `id`, `user_id`, `category_id`, `amount`, `description`, `expense_date`, `created_at` | `id` primary key; `user_id` and `category_id` foreign keys, not null; `amount` greater than 0 and at most 10000; `description` trimmed length 1–200; dates stored as `YYYY-MM-DD` (`created_at` with time). |
| `approvals` | `id`, `expense_id`, `status`, `reviewer_id`, `comment`, `review_date` | `id` primary key; `expense_id` foreign key, unique, not null; `status` in (`pending`, `approved`, `denied`), default `pending`; `reviewer_id` foreign key to `users`, null until reviewed; `review_date` null until reviewed. A `pending` row has no reviewer or review date; an `approved` or `denied` row has both. |
| `auth_tokens` | `id`, `token`, `user_id`, `created_at`, `expires_at` | `id` primary key; `token` unique, not null (a random value such as a UUID); `user_id` foreign key, not null; `expires_at` is 30 minutes after `created_at`. Signing out deletes the row. |

### 8.3 Notes for testers

- Amounts stored as `REAL` can drift when summed (for example 0.1 + 0.2); round report values to 2 decimals. MySQL `DECIMAL` values return to Python as `Decimal`; convert them in `db.py`.
- Wrap driver errors in the project's `DatabaseError` so the API can return 503.
- Expired tokens are rejected even if their rows still exist; removal of expired rows is optional.

### 8.4 Seed and test data

| Data | Minimum |
|------|---------|
| Managers | 2 |
| Employees | 5 |
| Categories | 6 |
| Expenses | 40 across all statuses and all employees, including boundary rows (amount 0.01 and 10000.00, a date exactly 90 days old, a 200-character description) |
| Bad import file | A separate CSV/JSON with at least 10 invalid rows covering each rule in Section 7, plus duplicates |
| Test users | One locked-out user, one employee with no expenses, and one employee with only denied expenses, for UI and API tests |

A reset script (see Section 9.3) restores this data; the reset endpoint (API-S2) is an optional alternative. Test credentials are supplied through configuration, not written in test code.

---

## 9. Testing Requirements

Testing is the main graded outcome. Test work starts as soon as the first features exist and is continuous; it is not a final step. Each check belongs at the lowest level that can reliably detect the problem, and it is not repeated at every level.

### 9.1 Test strategy by level

| Level | What is tested | Tool | Minimum |
|-------|----------------|------|---------|
| Manual | New GUI, API, and accessibility behavior; business rules are covered by automated tests | Documented cases, executed, results recorded | 40 cases, at least 40% negative or boundary |
| Unit (PyTest) | Core package and new API components (token handling, lockout, error mapping, report math) | PyTest, `unittest.mock` | Existing core suite stays green; 15 new test items |
| SQL validation (PyTest) | Data-integrity queries run against the test database | `.sql` files executed by tests; each expects zero violation rows | Existing queries plus 3 new ones (Section 9.8) |
| API automation | Every endpoint: success, authentication, authorization, validation, state conflicts | Python Requests with PyTest | 40 executed test items |
| API exploration | The same API as a collection with environment variables and test scripts | Postman | 25 requests with assertions |
| UI automation (main) | End-to-end flows through the GUI | Playwright (Python) | 20 tests |
| UI automation (second) | A subset of flows | Selenium WebDriver (Python) | 8 tests |
| UI automation (comparison) | Scenarios ported from the Playwright suite | Cypress (JavaScript) | 4 tests, including 1 visual check |
| BDD acceptance | Key acceptance scenarios in business language | Cucumber-JVM, Selenium in Java | 8 scenarios in at least 3 feature files |
| Accessibility | Main GUI pages | Automated scan, keyboard and screen-reader checks | 5 pages audited |

"Executed test items" counts each parametrized case separately.

### 9.2 Test documents

1. **Test plan**: scope and out-of-scope per level, approach, environments and browsers, entry and exit criteria, risks, schedule, roles, and deliverables.
2. **Requirements analysis and RTM**: ambiguities found, testable statements, and a traceability matrix from every FR, API, UI, ACC, and CI requirement to manual cases, automated tests, and defects.
3. **Test design document**: the designed test cases and the technique used to derive each one.
4. **Framework design document** (`docs/framework-design.md`): architecture, tool roles and why each tool is used where it is, folder structure, naming and locator conventions, how to run each suite locally and in the pipeline, reporting, and how to add a new test.
5. **Regression and risk plan**: risk-ranked features, the regression subset, and the smoke subset with reasons.
6. **Accessibility report**: pages audited, method, findings with severity, fixes, and rescan results.
7. **Test summary report** (final): see 9.11.

### 9.3 General automation requirements

| Area | Requirement |
|------|-------------|
| Structure | One folder per suite as in Section 4.2; shared fixtures in `conftest.py`; settings (base URL, credentials, browser) from configuration |
| Fixtures | Fixtures reset the application to seed data using a reset script (or the reset endpoint, API-S2, if built), sign in test users, and clean up after themselves; at least two fixture scopes are used |
| Parametrization | Data-driven tests read data from CSV or JSON files in `tests/data/` (API) or in the UI suite's `data/` folder (UI) |
| Markers | `smoke`, `regression`, `api`, `ui`, `a11y`, `negative`, `boundary`. The smoke subset has 15 or fewer tests and runs in under 3 minutes. |
| Traceability | Each test's docstring (or tag, in BDD) lists the requirement IDs it covers, for example `Covers: API-E1, VR-03` |
| Independence | Tests never depend on run order or on data created by another test |
| Waiting | No fixed sleeps. Use the tool's auto-waiting or explicit waits. |
| Failure evidence | Every failed UI test saves a screenshot (and a trace or video where the tool supports it) |
| Retries | Retries are allowed only for UI tests, at most once, and are documented. A test that needs a retry to pass is logged as a flaky-test defect. |
| Reporting | An HTML report per PyTest run, a Cucumber report for BDD, and a Cypress run summary; the final run's reports are kept in `docs/evidence/` |
| Known defects | A test that fails because of an open defect may be marked `xfail` or `skip` with the Jira ID in the reason; never deleted |

### 9.4 UI automation requirements

| Tool | Requirements |
|------|--------------|
| Playwright (Python) | Page Object Model with one page object per page; at least one custom fixture that provides a signed-in page for a role; JSON test data for at least 3 data-driven tests; covers sign-in (valid, invalid, locked), submit with field errors, edit and delete (including the browser confirmation dialog), the decision dialog, report with date range, and CSV download; at least 2 role-protection tests |
| Selenium (Python) | Page Object Model; explicit waits only; covers sign-in, submit, list filtering, and the decision flow; at least one test that handles a dialog and one that selects from a dropdown; screenshots on failure |
| Cypress | Four scenarios ported from the Playwright suite (for example sign-in, submit, delete, and report); at least one visual check; a short comparison note (`docs/tool-comparison.md`) covering setup effort, speed, debugging, stability, and recommendation |

### 9.5 BDD requirements (Cucumber)

- A Maven project in `bdd/` using Cucumber-JVM, JUnit, and Selenium in Java.
- Scenarios are written from the user stories in Section 5 and use business language, not locators or element names.
- At least one `Background`, at least one `Scenario Outline` with 4 or more `Examples`, and at least one `Rule`.
- Step definitions are reusable and use page classes; hooks open and close the browser and capture a screenshot on failure.
- Tags: `@smoke` and `@regression` at minimum. The pipeline can run each set separately (CI-2).
- A Cucumber report is generated and published (CI-3).
- Appendix B shows the expected style.

### 9.6 API testing requirements

| Area | Requirement |
|------|-------------|
| Postman | A collection grouped by resource; environment variables for base URL and token; a login request that stores the token; test scripts on every request checking status code and key response fields; a negative request for each endpoint (no token, wrong role, invalid input) |
| Requests + PyTest | Every endpoint in Section 6.2; status code, response body, and headers checked; error responses checked against the format in API-X3 |
| Authentication | Missing, malformed, expired (clock mocked), and signed-out tokens; wrong role; another employee's expense; lockout after 3 failures and release after 5 minutes (clock mocked) |
| Validation | Boundary and partition cases for every rule in Section 7 as data-driven tests |
| State | Edit, delete, and decide on non-pending expenses; deciding the same expense twice; edit after a decision |
| Isolation | Each test starts from seed data or creates its own data; no test relies on another |
| Mocking | At least 5 tests use mocking (`unittest.mock` or an HTTP mocking approach) to simulate failures, for example a database error returning 503, an unexpected exception returning 500 without internal details, or an expired token |
| Reusable framework | A small API client class and shared helpers (authentication, request building, response checks) used by all API tests |

### 9.7 Accessibility testing requirements

- Audit at least 5 pages: sign-in, employee list, expense form, manager pending page with the decision dialog open, and reports.
- Run an automated accessibility scan on each page and record the results.
- Complete a keyboard-only walkthrough of sign-in, submit, delete, review, and report flows.
- Perform a screen-reader check of at least two pages (sign-in and the expense form) and record what is announced.
- Analyze at least 5 findings: severity, user impact, the accessibility principle affected (perceivable, operable, understandable, or robust), and the fix.
- Fix the critical and serious findings, rescan, and record the before and after results.
- Add the automated scan to the test suite and the pipeline (CI-3).

### 9.8 SQL validation checks

Write these as standard-SQL `.sql` files in `sql/validation/` and run them from PyTest:

1. Orphan expenses (no matching user).
2. Orphan approvals (no matching expense).
3. Expenses with no approval row.
4. Expenses with more than one approval row.
5. `pending` approvals that have a reviewer or review date.
6. `approved` or `denied` approvals missing reviewer or review date, or with a non-manager reviewer.
7. Expenses with amount outside 0–10,000 or description length outside 1–200.
8. Totals per employee and per category equal the values returned by the report endpoint (compare the SQL result to the API result).
9. Tokens with no matching user.
10. Tokens whose expiry is not after their creation time.
11. Duplicate tokens.

### 9.9 Defect management

- Log defects in Jira using a standard defect lifecycle. Required fields: summary, steps to reproduce, expected, actual, severity, priority, environment (browser and version where relevant), evidence, and the related requirement and test case.
- At least **12 defects** in total, including at least 3 found in another team's application during peer testing, at least 3 accessibility defects, and at least 1 found first by an automated test.
- Show at least one defect through the full cycle (new → fixed → retested → closed) and one that was reopened or rejected, with reasons.
- Justify severity. Do not log the same defect twice.

### 9.10 Test effectiveness check

Introduce **3 small defects** in a scratch branch, one in an API rule, one in GUI behavior, and one in a database constraint. For each, record which test level found it first and which tests failed. If no test fails, add a test. Revert with Git. Record results in `docs/mutation-check.md`.

### 9.11 Test exit criteria and final report

The release candidate is accepted when:

- All Must requirements have at least one executed manual case and one automated test, and appear in the RTM.
- 100% of smoke tests pass, and all other automated tests pass except those marked `xfail` or `skip` with a defect ID.
- No open Critical or High defects. Open Medium and Low defects are listed with a reason.
- No unresolved critical or serious accessibility scan findings on the audited pages.
- Two full manual execution cycles are recorded; the second is limited to the regression subset.
- The pipeline on the main branch is green, and the final reports are available as pipeline artifacts.
- The test summary report is complete: scope, execution results by level, defect summary by severity and status, requirement coverage percentage, automation summary (including flaky tests), accessibility results, test effectiveness check results, known issues, and a go/no-go recommendation.

---

## 10. CI/CD Requirements

The pipeline is defined in `.gitlab-ci.yml` at the repository root and runs the test suites automatically. A runner with the required browsers and tools is provided for the pipeline.

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| CI-1 | The pipeline has clear stages and jobs. | Stages such as `build`, `test`, and `report`. The `build` stage installs dependencies and starts the application with a health check (API-S1). The `test` stage has separate jobs for the core tests, API tests, Playwright, Selenium, BDD, and the accessibility scan. | Must |
| CI-2 | Different events run different suites. | Every push runs the core tests, API tests, and the smoke subsets of the UI and BDD suites. Merge requests and the main branch run all suites. | Must |
| CI-3 | Reports and evidence are published as artifacts. | HTML test reports, the Cucumber report, accessibility scan output, and failure screenshots, traces, or videos are kept as job artifacts. | Must |
| CI-4 | Secrets and configuration are managed safely. | Database settings, test credentials, and the base URL come from CI/CD variables; sensitive ones are masked. No secret appears in the repository, in logs, or in artifacts. | Must |
| CI-5 | The pipeline gates changes. | A failing required job fails the pipeline. Required jobs are not allowed to fail silently. Merging to the main branch requires a passing pipeline. | Must |
| CI-6 | The pipeline works on the chosen database. | MySQL teams use connection details from CI/CD variables; SQLite teams use a temporary file. Test data is restored with the reset script (or API-S2, if built) and not shared between jobs. | Must |
| CI-7 | The pipeline is documented and efficient. | `README.md` explains stages, jobs, variables, and how to re-run a job. A full pipeline finishes in about 15 minutes or less. | Should |

---

## 11. Engineering Practices

| Area | Requirement |
|------|-------------|
| Git | One repository for the team. One feature branch per Jira item, named `feature/EM-<id>-short-name`. Changes reach `main` through merge requests reviewed by the other team member, and only when the pipeline passes. Commit messages start with the Jira key. At least one merge conflict resolved and described in `docs/git-notes.md`. Both members have meaningful commits and reviews. |
| Jira | Epics for the GUI, API, framework, accessibility, and pipeline; stories from Section 5; tasks for work; bugs for defects. Board columns reflect the workflow used. |
| Code | Follow the layout in Section 4. Docstrings on public functions. Business rules only in the core package. No credentials in code or logs. |
| Dependencies | `requirements.txt` for Python, `pom.xml` for the Cucumber module, and `package.json` for Cypress. Use a Python virtual environment. |
| Documentation | `README.md` with setup, how to run the application, how to run each suite, and how to run the pipeline locally where possible. |

---

## 12. Deliverables Checklist

| # | Deliverable | Location |
|---|-------------|----------|
| 1 | REST API application (FastAPI or Flask) and core package | `api/`, `expense_manager/` |
| 2 | Web GUI | `web/` |
| 3 | Schema, seed data, validation queries, and database setup steps in the README | `sql/<engine>/`, `sql/validation/`, `data/` |
| 4 | Test plan, requirements analysis and RTM, test design, regression and risk plan | `docs/` |
| 5 | Framework design document and tool comparison note | `docs/framework-design.md`, `docs/tool-comparison.md` |
| 6 | Manual test cases with execution results (2 cycles) | `docs/test-cases/` |
| 7 | PyTest suites: core, SQL, API, Playwright, Selenium | `tests/` |
| 8 | Postman collection and environment | `postman/` |
| 9 | Cypress tests | `cypress/` |
| 10 | Cucumber BDD module | `bdd/` |
| 11 | Accessibility report | `docs/accessibility-report.md` |
| 12 | Pipeline definition and a successful pipeline run | `.gitlab-ci.yml`, link or screenshot in `docs/evidence/` |
| 13 | Reports from the final run | `docs/evidence/` |
| 14 | Defect log (Jira export or summary table) | `docs/defects.md` |
| 15 | Test effectiveness check | `docs/mutation-check.md` |
| 16 | Git notes | `docs/git-notes.md` |
| 17 | Test summary report | `docs/test-summary.md` |
| 18 | Final presentation (15 minutes per team: live demo of the application, framework walkthrough, a pipeline run, and defect and coverage summary) and individual Q&A | Live |

---

## 13. Definition of Done

A feature is done when the requirement is implemented in the API and the GUI; validations and messages are as specified; it has automated tests at the appropriate levels and a manual case where needed; it meets the accessibility requirements; the pipeline passes; the code is reviewed and merged by merge request; the Jira item is closed; and the RTM is updated.

---

## 14. Evaluation Criteria

Each team is evaluated on the application, the test work, and collaboration. Testing and quality work account for about 65 of the 100 points.

| Area | Points | What meets expectations |
|------|--------|-------------------------|
| API and application functionality | 20 | All Must requirements work through the API and the GUI; rules in Section 7 are enforced; errors follow the standard format |
| Code quality and structure | 5 | Layered design; business rules in the core package; readable names; no duplicated validation |
| Test design and documentation | 15 | Test plan, RTM, at least 40 clear manual cases, framework design document, regression and risk plan |
| UI automation | 15 | Playwright, Selenium, and Cypress counts in 9.1 and requirements in 9.4 met; Page Object Model; reliable waiting; screenshots on failure; useful comparison note |
| API automation | 10 | Requests suite and Postman collection meet 9.1 and 9.6; assertions are meaningful; tests are isolated and data-driven where specified; mocking used appropriately |
| BDD layer | 5 | Scenarios are written in business language, follow 9.5, and run with a report |
| Accessibility | 5 | Audit, analysis, fixes, and rescan completed as in 9.7 |
| CI/CD pipeline | 10 | CI-1 to CI-6 met; reports published; secrets handled safely; pipeline green on main |
| Defect management and execution evidence | 5 | Clear, well-classified defects through the lifecycle; two execution cycles; test effectiveness check completed |
| Git and collaboration | 5 | Feature branches, merge requests, reviews, conflict resolution, balanced contributions |
| Final presentation and Q&A | 5 | Clear demonstration, an honest test summary, and each member able to explain their own code and tests |

---

## 15. Stretch Goals

Stretch goals are optional. They are not required for the exit criteria and are not scored unless the Must requirements are complete first.

| ID | Stretch goal | Description |
|----|--------------|-------------|
| SG-1 | Reset endpoint (API-S2) | `POST /test/reset` in test mode restores the seed data, so fixtures can reset the application over HTTP. |
| SG-2 | Fault endpoint (API-S3) | `POST /test/fault` in test mode switches a simulated database outage on and off, so the error banner (UI-10) can be tested. Requires SG-1's test mode setup. |
| SG-3 | Error banner tests in Playwright | At least 3 tests for the banner, using SG-2 (see below). |
| SG-4 | Cypress pipeline job | A pipeline job that runs the Cypress scenarios, if the runner supports it. |
| SG-5 | Contrast check (ACC-6) | Check that normal text has at least 4.5:1 contrast and fix failures. |

### Suggested error banner tests (SG-3)

The banner text is `The service is unavailable. Please try again.` (UI-10). Each test switches the outage on, performs the action, checks the banner, switches the outage off, retries, and confirms the banner disappears.

1. **Employee list during an outage.** Open the employee expense list. The banner is shown, with no table and no raw error text.
2. **Submit form during an outage.** Fill in and submit a valid expense. The banner is shown and the values entered in the form are kept.
3. **Manager decision during an outage.** Open the pending page and try to approve or deny an expense. The banner is shown and the dialog does not claim the decision was saved.

---

## Appendix A: Required Fields for Templates

**Test case:** ID, requirement IDs, title, technique, type (positive/negative), priority, preconditions, steps, test data, expected result, actual result, status (pass/fail/blocked), defect ID, cycle number, executed by, date.

**Defect:** ID, summary, requirement/test case, steps to reproduce, expected, actual, severity, priority, environment (OS, browser, application commit), evidence, status, reporter, assignee, fix commit or merge request, retest result.

---

## Appendix B: Example Gherkin Style

```gherkin
@regression
Feature: Expense submission
  As an employee
  I want to submit an expense
  So that I can request reimbursement

  Background:
    Given I am signed in as an employee

  @smoke
  Scenario: Submit a valid expense
    When I submit an expense of 45.50 in category "Meals" with description "Team lunch"
    Then I see the confirmation message
    And the expense appears in my list with status "pending"

  Scenario Outline: Reject an invalid amount
    When I submit an expense of <amount> in category "Travel" with description "Taxi"
    Then I see the amount error "<message>"

    Examples:
      | amount   | message                             |
      | 0        | Amount must be greater than 0.      |
      | 10000.01 | Amount must not exceed 10,000.00.   |
      | 12.345   | Amount can have at most 2 decimals. |
      | abc      | Amount must be a number.            |
```

The messages in the examples are illustrative; use the exact messages your application defines.
