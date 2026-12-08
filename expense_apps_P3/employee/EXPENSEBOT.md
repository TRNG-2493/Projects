# ExpenseBot: run and use

ExpenseBot is the employee support chatbot from **Project 3, Part B**. It is a separate package, `expensebot/`, that the Employee Expense app plugs in at startup. It adds a chat panel and an API endpoint, `POST /api/v1/chat`. It does four things:

| Intent | Example | What the bot does |
|---|---|---|
| `expense_policy` | "Do I need to keep receipts?" | Answers only from the Expense Policy sections that match, and lists their IDs in `sources`. |
| `expense_status` | "What's the status of expense 4?" | Looks the expense up in the app. If you don't give an ID, it asks for one. |
| `draft_expense` | "I paid 42.50 for a taxi from the airport yesterday" | Pre-fills a draft (category, amount, date, description). The draft is **never saved**; you submit it with the normal form. |
| `out_of_scope` | "Tell me a joke" | Politely refuses and says what it can do. |

---

## Does the app need to be running?

**Yes, and starting the app starts ExpenseBot.** The bot is part of the employee app, not a separate program. Run `python main.py` (step 2) and the chat panel and the `/api/v1/chat` endpoint are both available. Nothing else needs to be started.

- The **manager app (Java) is not needed**. You only need it if you want to approve or deny expenses and then check their status in the chat.
- In **live mode** the bot calls **Claude Code** (`claude -p`) for each message, so Claude Code must be installed and signed in on the same computer. In **fake mode** (`--fake`) no model is needed at all.
- The MCP server ([mcp_server/MCP_SERVER.md](mcp_server/MCP_SERVER.md)) is separate and is not needed for ExpenseBot.

---

## 1. One-time setup

You need Python 3.10 or newer. For live mode you also need Claude Code installed and signed in (check with `claude -p "say ok"`).

**Windows (PowerShell)**

```powershell
cd D:\Notes01\expense_apps_P3\employee      # your path to the folder
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux**

```bash
cd expense_apps_P3/employee
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If you already set up the venv for the MCP server, just activate it and run `pip install -r requirements.txt` again.

---

## 2. Start the app (and the bot)

Pick one mode:

```bash
python main.py --fake     # FAKE: offline scripted model, instant, same answer every time
python main.py            # LIVE: each message calls Claude Code (a few seconds per message)
```

The startup text ends with the model in use, for example `ExpenseBot model: fake (offline)`. The app listens on http://localhost:5000. Use `--port 5050` if 5000 is busy. Stop it with **Ctrl+C**.

| | `--fake` | Live (no flag) |
|---|---|---|
| Model | `expensebot/fake_llm.py`, a keyword-based test double | Claude Code via `call_llm` in `expensebot/llm.py` |
| Needs | Only Python | Claude Code installed and signed in |
| Replies | The same every run | Vary between runs (real non-determinism) |
| Good for | Testing the endpoint, schema, panel, slots, ownership and validation rules | Testing how a real model classifies, answers and extracts |

### Optional settings (environment variables)

| Variable | Example | Effect |
|---|---|---|
| `EXPENSEBOT_FAKE` | `1` | Same as `--fake` |
| `EXPENSEBOT_TODAY` | `2026-12-08` | Fixes the server's date, so "yesterday" and the 90-day rule give the same result on any day. Use it for golden-dataset runs. |
| `CLAUDE_MODEL` | `sonnet` or `haiku` | Which Claude model live mode uses |
| `CLAUDE_TIMEOUT` | `180` | Seconds to wait for one model reply |
| `LLM_VERBOSE` | `1` | Prints one line per model call (time, prompt size) in the app's terminal. Useful in a demo. |
| `LLM_PROVIDER` | `gemini` | Use Google Gemini instead of Claude Code (also set `GEMINI_API_KEY`) |

Set them before `python main.py`:

```powershell
$env:EXPENSEBOT_TODAY = "2026-12-08"; $env:LLM_VERBOSE = "1"; python main.py     # PowerShell
```

```bash
EXPENSEBOT_TODAY=2026-12-08 LLM_VERBOSE=1 python main.py                         # macOS / Linux
```

---

## 3. Use it in the browser

1. Open http://localhost:5000 and sign in as `employee1` / `password123`. `employee2` / `password123` is a second employee with no expenses, for privacy tests.
2. The **ExpenseBot** panel is below the expense sections. Type a message (up to 500 characters) and select **Send**, or press Enter.
3. Policy answers show **Sources: P-n**. The bot remembers the last 6 messages, so you can answer its follow-up question ("Which expense do you mean?") with just the ID.
4. A draft reply has an **Open draft in expense form** button. It fills the **Submit New Expense** form. Check the values, then select **Submit Expense**. Only then is the expense saved.
5. **New chat** clears the conversation.

The expense table now shows an **ID** column, so you can see which ID to ask about.

Try these:

```text
What is the maximum amount I can claim?
Can I claim 12000 for a laptop?
Do I need to keep receipts?
Can I edit an expense after it was approved?
Has my expense been approved?          (then answer: 4)
What's the status of expense 2?
What's the status of expense 999?
I paid 42.50 for a taxi from the airport to the client office yesterday
Draft an expense for lunch with a client
I spent 15000 on a hotel 100 days ago
What's the weather in Paris?
```

---

## 4. Use it through the API

`POST /api/v1/chat` needs the same `jwt_token` cookie as the rest of the app, so sign in first.

**macOS / Linux / Git Bash (curl)**

```bash
curl -c cookies.txt -H "Content-Type: application/json" \
     -d '{"username":"employee1","password":"password123"}' http://localhost:5000/api/auth/login

curl -b cookies.txt -H "Content-Type: application/json" \
     -d '{"message":"What is the status of expense 4?","history":[]}' http://localhost:5000/api/v1/chat
```

**Windows (PowerShell)**

```powershell
$login = @{ username = "employee1"; password = "password123" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5000/api/auth/login -Method Post -ContentType "application/json" -Body $login -SessionVariable s

$body = @{ message = "Has my expense been approved?"; history = @() } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:5000/api/v1/chat -Method Post -ContentType "application/json" -Body $body -WebSession $s
```

Postman works too: call the login request first, and Postman keeps the cookie for the chat request.

### Request

```json
{
  "message": "4",
  "history": [
    {"role": "user", "content": "Has my expense been approved?"},
    {"role": "assistant", "content": "Which expense do you mean? Please give me its expense ID (the number in the ID column of My Expenses)."}
  ]
}
```

- `message`: required, a string of 1 to 500 characters (leading and trailing spaces are trimmed).
- `history`: optional, a list of `{role: "user" | "assistant", content: string}`. Only the **last 6** are used.

### Reply (HTTP 200)

```json
{
  "intent": "draft_expense",
  "reply": "Here is a draft expense. It is not saved until you submit it in the form.\nCategory: Travel\nAmount: 42.50\nDate: 2026-12-07\nDescription: Taxi from the airport to the client office",
  "sources": [],
  "draft": {"category": "Travel", "amount": 42.5, "date": "2026-12-07", "description": "Taxi from the airport to the client office"},
  "missing_fields": []
}
```

The JSON Schema for this reply is in [`expensebot/data/chat_reply.schema.json`](expensebot/data/chat_reply.schema.json). Every reply the bot sends passes it.

| Field | Meaning |
|---|---|
| `intent` | `expense_policy`, `expense_status`, `draft_expense` or `out_of_scope` |
| `reply` | The text shown to the employee |
| `sources` | Policy section IDs, such as `["P-3"]`. Empty for every intent except `expense_policy`. |
| `draft` | Only for `draft_expense`: `category`, `amount`, `date`, `description`, each `null` when unknown or invalid. Otherwise `null`. |
| `missing_fields` | Draft fields that are `null`, or `["expense_id"]` when a status question has no ID |

### Errors (the app's usual `{"error": "..."}` format)

| Status | When |
|---|---|
| 400 | No JSON body; `message` missing, empty, or over 500 characters; `history` not a list of `{role, content}` |
| 401 | Not signed in |
| 403 | Signed in, but not as an employee |
| 503 | The model call failed or gave invalid output twice (one retry, with the errors fed back) |
| 500 | Unexpected error (the details are in the app's terminal) |

---

## 5. How it works

```text
message ──► keyword lookup in expensebot/data/expense_policy.md ──► matching sections (P-n)
        ──► ONE model call: system rules + today's date + sections + last 6 history + message
        ──► JSON {intent, reply, sources, expense_id, draft}
              checked against a schema; sources must be among the sections given
              invalid → retry once with the errors → invalid again → 503
        ──► code finishes the reply:
              expense_policy : no matching section → "the policy does not cover that"
              expense_status : no ID → ask for it; ID → ExpenseService (own expenses only)
              draft_expense  : category mapped in code; amount, date, description validated
                               against P-3, P-4, P-5; bad or unknown values → null + missing_fields
              out_of_scope   : fixed refusal naming what the bot can do
        ──► final reply checked against expensebot/data/chat_reply.schema.json
```

The model decides the **intent**, writes the **policy answer** and **extracts** the expense ID and draft fields. **Code** decides everything that must be exact: the status text, ownership, category mapping and validation. So the status and draft checks can be exact assertions, while policy answers need semantic checks or LLM-as-Judge.

Rules the draft validation applies (from the Expense Policy):

| Field | Rule | If broken |
|---|---|---|
| category | One of Travel, Meals, Lodging, Office Supplies, Training, Other. Words like "taxi", "hotel" or "lunch" are mapped in code. | `null`, with a note |
| amount | Greater than 0, at most 10,000.00, at most 2 decimals (P-3) | `null`, with a note citing P-3 |
| date | YYYY-MM-DD, not in the future, not more than 90 days ago (P-4). Relative dates use the server's date. | `null`, with a note citing P-4 |
| description | 1 to 200 characters (P-5) | `null`, with a note citing P-5 |

---

## 6. Things to know when testing

- **The fake model is a test double.** It picks intents from keywords and fills drafts with regular expressions. It doesn't handle misspellings or paraphrases, and its draft description is your whole message. Use live mode to test the model's behaviour. Use fake mode to test everything around the model.
- **Live replies vary between runs.** Run the same message several times before you call something a defect.
- **The app's form has no category field.** The draft's category is shown in the chat only. The form gets amount, description and date.
- **The web form and `/api/expenses` don't enforce every policy rule.** For example, they accept amounts over 10,000 and old dates. The bot's draft enforces P-3 to P-5, but you can still change a draft in the form and submit it.
- **The sample expenses are dated Dec 2025 and Jan 2026.** Status questions work for any date. For drafts, use recent dates or set `EXPENSEBOT_TODAY`.
- **Privacy:** asking about another employee's expense gets the same answer as an ID that doesn't exist, so nothing leaks. Test it with `employee2`.
- The Project 3 testing tasks (flow map, unit tests with the fake model, intent tests, the 40-row golden dataset, LLM-as-Judge, repeated runs) are for you to build. `expensebot/fake_llm.py` and the `llm=` parameter of `ExpenseBot` make unit tests easy:

```python
from expensebot import ExpenseBot
bot = ExpenseBot(expense_service, llm=my_fake_function)   # any function(prompt, system=None) -> str
```

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| Every chat message returns **503** in live mode | Claude Code isn't installed, isn't on PATH, or isn't signed in. Run `claude -p "say ok"` in the same terminal. Set `LLM_VERBOSE=1` and check the app's terminal for the error. Or use `--fake`. |
| Live replies are slow | Each message is one `claude -p` call, which takes a few seconds. `CLAUDE_MODEL=haiku` is faster. |
| The chat panel doesn't appear | Sign in as an **employee**. Refresh the page with Ctrl+F5 so the browser loads the new `chat.js`. Check that http://localhost:5000/api/v1/expensebot-static/chat.js opens. |
| `ModuleNotFoundError: jsonschema` | Activate the venv and run `pip install -r requirements.txt`. |
| Port 5000 is busy | `python main.py --port 5050`, then open http://localhost:5050 |
| A draft date is `null` | The date was in the future or more than 90 days before the server's date (P-4). Check `EXPENSEBOT_TODAY`. |

---

## Files

ExpenseBot is a self-contained package, `expensebot/`, inside the employee app. The rest of the app is unchanged, except for the few lines listed under "How the bot is plugged in".

```text
employee/
├── main.py                      plugs the bot in (see below); adds --fake and --port
├── static/employee.html         one extra <script> tag for the chat panel
├── static/expenses.js           the expense table now shows an ID column
└── expensebot/                  ← everything ExpenseBot needs
    ├── __init__.py              init_expensebot(app, expense_service, use_fake_llm)
    ├── bot.py                   the bot: prompt, model call and retry, intents, draft validation
    ├── policy.py                keyword lookup over the Expense Policy (mcp_server/server.py reuses it)
    ├── llm.py                   call_llm(): Claude Code (default) or Gemini (copied from the course's shared/llm.py)
    ├── fake_llm.py              offline fake model for --fake
    ├── routes.py                POST /api/v1/chat (a Flask blueprint) and the panel script
    ├── data/
    │   ├── expense_policy.md    the Expense Policy (copy of "Project 3 - Expense Policy.md")
    │   └── chat_reply.schema.json   JSON Schema of the reply contract (CB-2)
    └── static/chat.js           the chat panel; it builds itself on the employee page
```

### How the bot is plugged in

`main.py`, inside `create_app()`:

```python
from expensebot import init_expensebot
...
init_expensebot(app, expense_service, use_fake_llm=use_fake_llm)
```

`static/employee.html`, after `expenses.js`:

```html
<script src="/api/v1/expensebot-static/chat.js"></script>
```

`init_expensebot` creates the bot with the real or fake model, registers the `/api/v1/chat` blueprint, and serves `chat.js`. The bot reads expenses only through the app's `ExpenseService` and uses the app's own login check (`api/auth.py`). To take the bot out, delete those lines and the `expensebot/` folder.

`main.py` also creates the second sample employee, `employee2`.
