"""
Expense Manager MCP server (stdio).

Gives an MCP client such as Claude Code five tools for the Employee Expense app:

    list_expenses        list my expenses, optionally only pending / approved / denied
    get_expense          one of my expenses by ID, with its review status and comment
    submit_expense       submit a new expense (it is saved, exactly like the web form)
    check_policy         look up the Expense Policy sections that match a question
    get_expense_summary  counts and totals of my expenses by status

How it works:
- The expense tools call the RUNNING employee app over HTTP (default
  http://localhost:5000) and sign in as an employee, so the app's own login,
  ownership checks and validation all apply. Start the app first: python main.py
- check_policy reads expensebot/data/expense_policy.md directly and works without the app.

Settings (environment variables):
    EXPENSE_API_URL    base URL of the employee app   (default http://localhost:5000)
    EXPENSE_USERNAME   employee to sign in as          (default employee1)
    EXPENSE_PASSWORD   that employee's password        (default password123, the sample user)

Run it by hand from the employee folder (it then waits silently for an MCP client):
    python mcp_server/server.py
Register it with Claude Code: see mcp_server/MCP_SERVER.md.
"""
import http.cookiejar
import json
import os
import sys
import urllib.error
import urllib.request
from typing import Optional

try:                                   # mcp 2.x
    from mcp.server.mcpserver import MCPServer as _Server
    from mcp.server.mcpserver.exceptions import ToolError
except ImportError:                    # mcp 1.x
    from mcp.server.fastmcp import FastMCP as _Server
    from mcp.server.fastmcp.exceptions import ToolError

# The employee folder (one level up), so the shared expensebot package can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from expensebot.policy import PolicyService  # noqa: E402

API_URL = os.getenv('EXPENSE_API_URL', 'http://localhost:5000').rstrip('/')
USERNAME = os.getenv('EXPENSE_USERNAME', 'employee1')
PASSWORD = os.getenv('EXPENSE_PASSWORD', 'password123')
TIMEOUT_SECONDS = 15
VALID_STATUSES = ('pending', 'approved', 'denied')

mcp = _Server(
    'expense-manager',
    instructions=(
        'Tools for the Revature Expense Manager employee app. You act as the signed-in '
        'employee and can only see that employee\'s expenses. Use check_policy to answer '
        'policy questions and cite the section IDs it returns. submit_expense saves a real '
        'expense: confirm the amount, description and date with the user before calling it.'),
)
policy = PolicyService()


class ExpenseApiError(ToolError):
    """The employee app refused the request or could not be reached."""


class ExpenseApiClient:
    """A tiny HTTP client that signs in once and keeps the app's jwt_token cookie."""

    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url
        self.username = username
        self.password = password
        self.cookies = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.cookies))
        self.signed_in = False

    def _send(self, method: str, path: str, body: Optional[dict] = None):
        data = json.dumps(body).encode('utf-8') if body is not None else None
        request = urllib.request.Request(self.base_url + path, data=data, method=method,
                                         headers={'Content-Type': 'application/json'})
        try:
            with self.opener.open(request, timeout=TIMEOUT_SECONDS) as response:
                return response.status, json.loads(response.read() or b'{}')
        except urllib.error.HTTPError as err:
            try:
                payload = json.loads(err.read() or b'{}')
            except ValueError:
                payload = {'error': f'HTTP {err.code}'}
            return err.code, payload
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            raise ExpenseApiError(
                f'Cannot reach the employee app at {self.base_url} '
                f'({getattr(err, "reason", err)}). Start it first with: python main.py') from None

    def sign_in(self):
        status, payload = self._send('POST', '/api/auth/login',
                                     {'username': self.username, 'password': self.password})
        if status != 200:
            raise ExpenseApiError(f'Sign-in as {self.username!r} failed: '
                                  f'{payload.get("error", status)}. Check EXPENSE_USERNAME '
                                  f'and EXPENSE_PASSWORD.')
        if payload.get('user', {}).get('role') != 'Employee':
            raise ExpenseApiError(f'{self.username!r} is not an Employee account.')
        self.signed_in = True

    def call(self, method: str, path: str, body: Optional[dict] = None) -> dict:
        """Send a request, signing in first, and once more if the session expired."""
        if not self.signed_in:
            self.sign_in()
        status, payload = self._send(method, path, body)
        if status == 401:
            self.sign_in()
            status, payload = self._send(method, path, body)
        if status >= 400:
            raise ExpenseApiError(payload.get('error') or f'The app answered HTTP {status}')
        return payload


client = ExpenseApiClient(API_URL, USERNAME, PASSWORD)


@mcp.tool()
def list_expenses(status: Optional[str] = None) -> dict:
    """List the signed-in employee's expenses.

    Args:
        status: optional filter, one of "pending", "approved" or "denied".
                Leave it out to list every expense.
    """
    if status is not None:
        status = status.strip().lower()
        if status not in VALID_STATUSES:
            raise ToolError(f'status must be one of {", ".join(VALID_STATUSES)}')
    path = '/api/expenses' + (f'?status={status}' if status else '')
    payload = client.call('GET', path)
    return {'count': payload.get('count', 0), 'expenses': payload.get('expenses', [])}


@mcp.tool()
def get_expense(expense_id: int) -> dict:
    """Get one of the signed-in employee's expenses by its ID.

    Returns amount, description, date, status (pending, approved or denied),
    the manager's comment and the review date. Another employee's expense, or an
    ID that does not exist, is reported as not found.
    """
    if expense_id < 1:
        raise ToolError('expense_id must be a positive whole number')
    return client.call('GET', f'/api/expenses/{expense_id}')['expense']


@mcp.tool()
def submit_expense(amount: float, description: str, date: Optional[str] = None) -> dict:
    """Submit a NEW expense for the signed-in employee. This saves it in the app.

    Args:
        amount: amount in the company currency, for example 42.50 (no currency symbol).
        description: what the cost was and why it was needed, for example
                     "Taxi from airport to client office".
        date: date the cost was incurred, YYYY-MM-DD. Leave it out to use today.

    The app's own validation applies; its error message is returned if it refuses.
    The new expense starts as pending until a manager reviews it.
    """
    body = {'amount': amount, 'description': description}
    if date:
        body['date'] = date
    return client.call('POST', '/api/expenses', body)


@mcp.tool()
def check_policy(question: str) -> dict:
    """Find the Expense Policy sections that answer a question.

    Uses a keyword lookup over the official Expense Policy (sections P-1 to P-9).
    Answer only from the returned sections and cite their IDs. If no section is
    returned, the policy does not cover the question.
    """
    if not question or not question.strip():
        raise ToolError('question must not be empty')
    sections = policy.lookup(question)
    if not sections:
        return {'covered': False, 'sections': [],
                'note': 'The Expense Policy does not cover this. Ask your manager.'}
    return {'covered': True, 'sections': [s.to_dict() for s in sections]}


@mcp.tool()
def get_expense_summary() -> dict:
    """Summarise the signed-in employee's expenses: count and total amount per status."""
    expenses = client.call('GET', '/api/expenses').get('expenses', [])
    by_status = {s: {'count': 0, 'total': 0.0} for s in VALID_STATUSES}
    for expense in expenses:
        bucket = by_status.setdefault(expense['status'], {'count': 0, 'total': 0.0})
        bucket['count'] += 1
        bucket['total'] += float(expense['amount'])
    for bucket in by_status.values():
        bucket['total'] = round(bucket['total'], 2)
    return {
        'employee': USERNAME,
        'total_count': len(expenses),
        'total_amount': round(sum(float(e['amount']) for e in expenses), 2),
        'by_status': by_status,
    }


if __name__ == '__main__':
    mcp.run()   # stdio transport: an MCP client starts this process and talks over stdin/stdout
