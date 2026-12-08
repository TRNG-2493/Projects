# Expense Manager MCP Server: run and use

The MCP server lets an AI assistant such as **Claude Code** work with the Employee Expense app through five tools. You sign it in as one employee, and it can only see and change that employee's expenses.

| Tool | What it does | Changes data? |
|---|---|---|
| `list_expenses` | Lists your expenses. Optional `status`: `pending`, `approved` or `denied`. | No |
| `get_expense` | Gets one of your expenses by `expense_id`, with its status and the manager's comment. | No |
| `submit_expense` | Submits a new expense (`amount`, `description`, optional `date` as YYYY-MM-DD). It is saved, just like the web form. | **Yes** |
| `check_policy` | Finds the Expense Policy sections (P-1 to P-9) that match a `question`. | No |
| `get_expense_summary` | Counts and totals your expenses by status. | No |

---

## Does the app need to be running?

**Yes. Start the employee app first and leave it running.**

The server calls the running app at `http://localhost:5000` for four of the five tools: `list_expenses`, `get_expense`, `submit_expense` and `get_expense_summary`. It signs in as an employee, so the app's own login, ownership checks and validation still apply. If the app is not running, those tools return *"Cannot reach the employee app … Start it first with: python main.py"*.

`check_policy` reads `expensebot/data/expense_policy.md` directly and works without the app.

You **don't** start the MCP server yourself. Claude Code starts it in the background when it needs it, and stops it when you exit.

The manager app (Java) is not needed.

---

## 1. One-time setup

You need Python 3.10 or newer and Claude Code installed and signed in.

Open a terminal in the `expense_apps_P3/employee` folder.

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

`requirements.txt` now includes `mcp`, the MCP Python SDK. The server works with both `mcp` 1.x and 2.x.

---

## 2. Start the employee app (terminal 1)

```bash
python main.py
```

Leave this terminal open. Check that it is up by opening http://localhost:5000/health in a browser.

Sample users (created on first run):

| Username | Password | Role |
|---|---|---|
| `employee1` | `password123` | Employee (has sample expenses) |
| `employee2` | `password123` | Employee (no expenses; use it to test privacy) |
| `manager1` | `password123` | Manager (the employee app refuses manager sign-ins, so the MCP server can't use it) |

---

## 3. Register the server with Claude Code (once)

Run this in a **second** terminal from the `expense_apps_P3/employee` folder, with the venv active. Use the **full path** to the venv's Python, so Claude Code uses the Python that has the packages installed.

**Windows (PowerShell)**

```powershell
claude mcp add expense-manager `
  -e EXPENSE_API_URL=http://localhost:5000 `
  -e EXPENSE_USERNAME=employee1 `
  -e EXPENSE_PASSWORD=password123 `
  -- "$PWD\venv\Scripts\python.exe" "$PWD\mcp_server\server.py"
```

**macOS / Linux**

```bash
claude mcp add expense-manager \
  -e EXPENSE_API_URL=http://localhost:5000 \
  -e EXPENSE_USERNAME=employee1 \
  -e EXPENSE_PASSWORD=password123 \
  -- "$PWD/venv/bin/python" "$PWD/mcp_server/server.py"
```

Check that it connects:

```bash
claude mcp list            # expense-manager should show as connected
```

Inside Claude Code, `/mcp` shows the server and its five tools.

| Setting | Default | Meaning |
|---|---|---|
| `EXPENSE_API_URL` | `http://localhost:5000` | Where the employee app runs |
| `EXPENSE_USERNAME` | `employee1` | The employee the tools act as |
| `EXPENSE_PASSWORD` | `password123` | That employee's password |

To act as a different employee, remove the server and add it again with other values:

```bash
claude mcp remove expense-manager
```

By default `claude mcp add` registers the server for you, in this folder only. Add `--scope user` to use it from any folder.

---

## 4. Use it

Start Claude Code in any terminal (`claude`) and ask in plain language. For example:

- "List my pending expenses."
- "What's the status of expense 4? Did the manager leave a comment?"
- "Give me a summary of my expenses."
- "What does the expense policy say about receipts?"
- "Can I claim a 12,000 laptop?" (Claude should call `check_policy` and cite P-3.)
- "Submit a 42.50 taxi from the airport to the client office, dated yesterday."

Claude Code asks for your permission the first time it uses each tool. `submit_expense` saves a real expense. The server tells Claude to confirm the details with you first, but check before you approve it.

---

## 5. Try the tools without Claude (optional)

The **MCP Inspector** lets you call each tool by hand and see the raw request and response. It needs Node.js.

```bash
npx @modelcontextprotocol/inspector python mcp_server/server.py
```

It opens in your browser. Click **Connect**, then **Tools > List Tools**, pick a tool, fill in the arguments and click **Run Tool**. The app must still be running (step 2).

---

## 6. Ideas for testing

- **Tool discovery:** are all five tools listed, and do their descriptions explain the arguments?
- **Happy paths:** list (with and without each status), get, submit, summary, policy lookup.
- **Validation:** `status="bogus"`, `expense_id=0`, an empty `question`, `amount=-5`, an empty description, a date like `31-12-2026`. Compare what the tool returns with what the web form does.
- **Privacy:** sign in as `employee2` and ask for expense 4, which belongs to `employee1`. It must be "not found".
- **Policy rules:** submit an amount over 10,000, or a date 100 days ago. Does the app accept something the policy forbids? Log it as a defect if it does.
- **Policy lookup:** questions that should and should not match a section, and questions with no match (for example "what's the weather?" must return `covered: false`).
- **Failure modes:** stop the app and call a tool. Use a wrong password. Use a manager account.
- **Through Claude:** does Claude cite the policy section IDs? Does it confirm before submitting?

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| "Cannot reach the employee app at http://localhost:5000" | Start the app: `python main.py` (step 2). |
| "Sign-in as 'employee1' failed: Invalid credentials" | Check `EXPENSE_USERNAME` and `EXPENSE_PASSWORD`, then remove and add the server again. |
| "Sign-in as 'manager1' failed: Login failed" | The employee app only accepts employees. Use `employee1` or `employee2`. |
| `claude mcp list` shows **failed** | Run the server by hand to see the error: `venv\Scripts\python.exe mcp_server\server.py` (Windows) or `venv/bin/python mcp_server/server.py`, from the employee folder. If it waits silently, it is working; press Ctrl+C. A `ModuleNotFoundError: mcp` means the path points to the wrong Python. Use the venv's full path. |
| Tools don't show up in Claude Code | Start Claude Code from the folder where you ran `claude mcp add`, or register it with `--scope user`. |

## Files

The MCP server has its own folder inside the employee app. It shares the app's venv and `requirements.txt`.

```text
employee/
├── requirements.txt          includes mcp (install once for the app and the server)
├── mcp_server/
│   ├── server.py             the MCP server and its five tools
│   └── MCP_SERVER.md         this guide
└── expensebot/
    ├── policy.py             keyword lookup over the Expense Policy (check_policy reuses it)
    └── data/expense_policy.md   the Expense Policy
```

The server reads expenses only through the running app's HTTP API, so the app's own code is unchanged. To take the MCP server out, delete the `mcp_server/` folder and run `claude mcp remove expense-manager`.
