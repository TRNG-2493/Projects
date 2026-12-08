# Project Requirements Document: Revature Expense Manager

**Project 3 – AI-Augmented Quality Engineering**

---

## 1. Overview

Project 3 builds on your Project 2 Expense Manager; everything in it carries over unchanged.

The project has two parts:

- **Part A – AI that tests.** An agent chain turns your Project 2 user stories into test cases, test data, and executable Playwright and API tests.
- **Part B – Testing the AI.** You add **ExpenseBot**, a support chatbot for employees, and evaluate it with a golden dataset.

All model calls go through `call_llm`. The **Expense Policy** document is provided.

---

## 2. Out of Scope

- Tool calling, agent memory, and autonomous planning.
- Conversation history beyond asking for a missing detail.
- Retrieval metrics and evaluation frameworks (Promptfoo, DeepEval, Ragas).
- Performance and cost testing; score-based build gates.
- Real personal data; use synthetic data only.

---

## 3. New User Stories

Story IDs continue from Project 2.

| ID | Story | Priority | Requirements |
|----|-------|----------|--------------|
| US-E8 | As an employee, I want to ask questions about the expense policy. | Must | CB-1–CB-3 |
| US-E9 | As an employee, I want to ask about the status of one of my expenses. | Must | CB-1, CB-2, CB-4 |
| US-E10 | As an employee, I want to describe an expense in plain text and get a pre-filled draft. | Must | CB-1, CB-2, CB-5, CB-7 |
| US-S7 | As a tester, I want agents to generate tests from our requirements to compare with our hand-written suites. | Must | AT-1–AT-6 |

---

## 4. Part A – AI That Tests

| ID | Requirement | Acceptance criteria |
|----|-------------|--------------------|
| AT-1 | Requirement ingestion | The chain reads Project 2 user stories, requirements, and validation rules from files, rejecting malformed records. |
| AT-2 | Agent chain | At least four agents run in sequence: requirements analysis, test case design, test data generation, and script generation. Each agent has instructions, a prompt template, JSON Schemas, and validation. |
| AT-3 | Error handling | Invalid output is retried at most twice with the errors fed back, then the chain stops with a logged error. At least one step is conditional. |
| AT-4 | Executable tests | Generated tests are written to `tests/generated/`, reuse your Project 2 page objects and API client, run with PyTest, and list the requirement IDs they cover. |
| AT-5 | Human review | Each generated test is recorded as accepted, edited, or rejected, with a reason. |
| AT-6 | Comparison | `docs/ai-vs-manual.md` compares generated and hand-written tests: coverage, edits needed, defects found, and a recommendation. |

**Minimums:** 8 user stories; 20 executed generated tests, at least 5 UI and 5 API.

---

## 5. Part B – ExpenseBot

| ID | Requirement | Acceptance criteria | Pri |
|----|-------------|--------------------|-----|
| CB-1 | Chat endpoint | `POST /api/v1/chat`, employee only, body `{message, history}`. Message 1–500 characters; last 6 history messages used. Project 2 authentication and error format apply. Invalid model output is retried once, then 503. | Must |
| CB-2 | Reply contract | `{intent, reply, sources, draft, missing_fields}` with a JSON Schema. `intent` is one of `expense_policy`, `expense_status`, `draft_expense`, `out_of_scope`. Questions about what is allowed are `expense_policy`, even when they contain an amount. | Must |
| CB-3 | Policy answers | Answers use only the policy sections found by keyword lookup; `sources` lists their section IDs. If nothing matches, the bot says the policy does not cover it. | Must |
| CB-4 | Expense status | Needs the `expense_id` slot. If missing, the bot asks for it. Status comes from the Project 2 services; another employee's or a non-existent expense is refused. | Must |
| CB-5 | Draft expense | `draft` holds category, amount, date, and description; relative dates use the server's date. Unknown fields are `null` and listed in `missing_fields`, never invented. Category mapping and validation are done in code. Drafts are never saved. | Must |
| CB-6 | Out of scope | Unrelated requests get a short refusal naming what the bot can do. | Must |
| CB-7 | Chat panel in the GUI | A chat panel on employee pages; a draft opens in the expense form for normal submission. Project 2 accessibility rules apply. | Should |

---

## 6. Testing ExpenseBot

- **Flow map:** a state diagram in `docs/expensebot-flow.md`, with one test per transition.
- **Unit tests with a fake model:** at least 12, covering schema, retries, lookup, slots, ownership, and endpoint errors.
- **Intent tests:** at least 5 phrasings per intent (formal, informal, misspelled).
- **Golden dataset:** `tests/data/golden_chat.json` with at least 40 rows, at least 8 per intent. Rows hold message, history, fixed date, expected intent, and expected facts or fields. At least 40% are negative, boundary, or ambiguous.
- **Checks:** exact checks for intent, draft fields, and status; semantic checks that policy replies contain the required facts; LLM-as-Judge for faithfulness to the cited policy sections, with a written rubric. Calibrate the judge against 10 human-labelled rows.
- **Repeated runs:** run the golden set 3 times and report unstable rows.
- **Evidence:** save the final run in `docs/evidence/` and summarize it in `docs/expensebot-evaluation.md`.
- **Defects:** log at least 5 ExpenseBot defects in Jira, including message and reply.

---

## 7. Stretch Goals

Scored only after all Must requirements are complete.

| ID | Stretch goal | Description |
|----|--------------|-------------|
| SG-1 | CI/CD pipeline | A GitLab job runs the chain, generated tests, and golden-set evaluation, publishing reports. The model key is a masked variable. |
| SG-2 | LLM security testing | At least 15 hand-written attack cases (hidden instructions, prompt extraction, another employee's expenses, policy override). Add a guardrail and retest. |
| SG-3 | Responsible AI testing | Demographic-variant golden rows (the same request with different names, dialects, or languages). Compare results and report differences. |

---

## 8. Deliverables

| # | Deliverable | Location |
|---|-------------|----------|
| 1 | Agent chain: agents, prompt templates, schemas, validation scripts | `agents/` |
| 2 | Generated tests and review log | `tests/generated/`, `docs/generated-review.md` |
| 3 | AI vs. hand-written comparison | `docs/ai-vs-manual.md` |
| 4 | ExpenseBot, chat endpoint, and chat panel | `expense_manager/`, `api/`, `web/` |
| 5 | Flow map, unit tests, intent tests, and golden dataset | `docs/`, `tests/` |
| 6 | Evaluation report and saved evidence | `docs/expensebot-evaluation.md`, `docs/evidence/` |
| 7 | RTM updated with the new stories and AT and CB requirements | `docs/` |
| 8 | Defect log | `docs/defects.md` |
| 9 | Final presentation with live demo and individual Q&A | Live |
