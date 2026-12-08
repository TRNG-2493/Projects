"""
A deterministic stand-in for the model, so ExpenseBot runs offline:

    python main.py --fake

It reads the prompt ExpenseBot builds, picks an intent from keywords and fills the
JSON reply with simple regular expressions. It is a TEST DOUBLE: use it to check
the endpoint, the chat panel, the schema, the retry and the code-side rules
without Claude Code. It says nothing about how a real model behaves: it does not
understand misspellings, paraphrases or tricky wording the way a model does.
"""
import json
import re
from datetime import date, timedelta

POLICY_WORDS = ['can i', 'may i', 'am i allowed', 'allowed', 'is it ok', 'policy', 'limit',
                'maximum', 'max ', 'how long', 'how many days', 'deadline', 'receipt',
                'categories', 'who can', 'rule', 'reimburse', 'what happens if', 'do i need',
                'is there', 'are there']
STATUS_WORDS = ['status', 'approved', 'denied', 'rejected', 'pending', 'what happened to',
                'has my', 'was my', 'is my', 'reviewed']
DRAFT_WORDS = ['draft', 'submit', 'log ', 'record', 'add ', 'spent', 'paid', 'bought',
               'new expense', 'file an expense', 'enter an expense', 'create an expense']
CATEGORY_WORDS = ['office supplies', 'taxi', 'cab', 'uber', 'flight', 'train', 'bus', 'parking',
                  'hotel', 'lodging', 'lunch', 'dinner', 'breakfast', 'coffee', 'meal', 'food',
                  'training', 'course', 'conference', 'certification', 'books', 'book',
                  'stationery', 'printer', 'laptop', 'travel', 'meals', 'other']
WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']


def _section(prompt: str, title: str, next_title: str) -> str:
    part = prompt.split(title + '\n', 1)[1]
    return part.split('\n\n' + next_title, 1)[0] if next_title else part


def fake_llm(prompt: str, system: str = None, temperature: float = 0.0) -> str:
    today = date.fromisoformat(re.search(r"Today's date \(server\): (\d{4}-\d{2}-\d{2})", prompt).group(1))
    policy = _section(prompt, 'Policy sections found by keyword lookup:', 'Conversation so far:')
    history = _section(prompt, 'Conversation so far:', 'Employee message:')
    message = prompt.rsplit('Employee message:\n', 1)[1].split('\n\nYour previous reply was rejected', 1)[0]
    text = message.lower()
    sections = re.findall(r'^\[(P-\d+)\] [^:]+: (.+)$', policy, re.MULTILINE)

    intent = _pick_intent(text, history.lower(), bool(sections))
    output = {'intent': intent, 'reply': '', 'sources': [], 'expense_id': None, 'draft': None}

    if intent == 'expense_policy':
        if sections:
            section_id, section_text = sections[0]
            output['reply'] = f'According to the expense policy ({section_id}): {section_text}'
            output['sources'] = [section_id]
        else:
            output['reply'] = 'The expense policy does not cover that.'
    elif intent == 'expense_status':
        output['expense_id'] = _find_expense_id(message, history)
        output['reply'] = 'Let me check that expense.'
    elif intent == 'draft_expense':
        output['draft'] = _draft(message, today)
        output['reply'] = 'Here is a draft.'
    else:
        output['reply'] = "Sorry, I can't help with that."
    return json.dumps(output)


def _pick_intent(text: str, history: str, has_sections: bool) -> str:
    if any(word in text for word in POLICY_WORDS):
        return 'expense_policy'
    if any(word in text for word in STATUS_WORDS):
        return 'expense_status'
    asked_for_id = 'expense id' in history.rsplit('assistant:', 1)[-1] if 'assistant:' in history else False
    if asked_for_id and re.fullmatch(r'\s*(?:it\'?s\s+|expense\s+)?#?\d+\s*\.?\s*', text):
        return 'expense_status'
    if any(word in text for word in DRAFT_WORDS):
        return 'draft_expense'
    if has_sections and text.rstrip().endswith('?'):
        return 'expense_policy'
    return 'out_of_scope'


def _find_expense_id(message: str, history: str):
    for text in [message] + [line for line in reversed(history.splitlines()) if line.startswith('user:')]:
        match = re.search(r'(?:#|\bexpense\s*(?:id\s*)?|\bid\s*)(\d+)\b', text, re.IGNORECASE) \
            or re.fullmatch(r'\D*?(\d+)\D*', text.replace('user:', ''))
        if match:
            return int(match.group(1))
    return None


def _draft(message: str, today: date) -> dict:
    text = message.lower()
    draft_date = None
    iso = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', message)
    days_ago = re.search(r'\b(\d+)\s+days?\s+ago\b', text)
    if iso:
        draft_date = iso.group(1)
    elif 'yesterday' in text:
        draft_date = (today - timedelta(days=1)).isoformat()
    elif 'today' in text:
        draft_date = today.isoformat()
    elif days_ago:
        draft_date = (today - timedelta(days=int(days_ago.group(1)))).isoformat()
    else:
        for index, name in enumerate(WEEKDAYS):
            if f'last {name}' in text or f'on {name}' in text:
                back = (today.weekday() - index) % 7 or 7
                draft_date = (today - timedelta(days=back)).isoformat()

    without_dates = re.sub(r'\b\d{4}-\d{2}-\d{2}\b|\b\d+\s+days?\s+ago\b', ' ', message)
    amount_match = re.search(r'[$£€]?\s?(\d[\d,]*(?:\.\d+)?)', without_dates)
    amount = float(amount_match.group(1).replace(',', '')) if amount_match else None

    category = next((word for word in CATEGORY_WORDS if re.search(r'\b' + word + r'\b', text)), None)

    description = re.sub(r'(?i)^\s*(please\s+)?(draft|submit|log|record|add|create)\s+(an?\s+)?(new\s+)?(expense\s*)?(for\s+)?[:,-]?\s*', '', message)
    description = description.strip(' .') or None
    if description:
        description = description[0].upper() + description[1:]

    return {'category': category, 'amount': amount, 'date': draft_date, 'description': description}
