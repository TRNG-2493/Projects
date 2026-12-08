"""
Expense Policy lookup (used by ExpenseBot and the MCP server).

Loads expensebot/data/expense_policy.md, splits it into sections by their IDs (P-1 ... P-9)
and finds the sections that match a question by simple keyword overlap.
No model is involved: the same question always returns the same sections.
"""
import os
import re
from dataclasses import dataclass
from typing import List, Optional

DEFAULT_POLICY_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'data', 'expense_policy.md')

# Words too common to say anything about which section a question is about.
STOPWORDS = {
    'a', 'an', 'the', 'is', 'are', 'am', 'was', 'be', 'i', 'me', 'my', 'we', 'our', 'you',
    'your', 'it', 'its', 'to', 'of', 'for', 'on', 'in', 'at', 'by', 'with', 'and', 'or',
    'what', 'how', 'when', 'which', 'who', 'why', 'can', 'could', 'do', 'does', 'did',
    'will', 'would', 'should', 'there', 'this', 'that', 'these', 'those', 'any', 'all',
    'if', 'so', 'than', 'then', 'no', 'not', 'only', 'get', 'have', 'has', 'about',
    'expense', 'expenses', 'policy', 'please', 'tell', 'know', 'want', 'need', 'one',
    'use', 'through', 'manager', 'employee', 'some', 'many', 'much', 'per',
}

# Extra words that point to a section even when the section text does not use them.
SECTION_KEYWORDS = {
    'P-1': ['claim', 'eligible', 'eligibility', 'who'],
    'P-2': ['category', 'categories', 'travel', 'meals', 'meal', 'lodging', 'hotel',
            'office', 'supplies', 'training', 'course', 'other', 'food', 'taxi', 'flight'],
    'P-3': ['amount', 'limit', 'maximum', 'max', 'minimum', 'cap', 'decimal', 'currency',
            'dollar', 'dollars', 'cost', 'price', 'spend', 'over', 'above'],
    'P-4': ['deadline', 'late', 'old', 'days', 'day', 'time', 'future', 'date', 'dated',
            'when', 'ago', 'month', 'months'],
    'P-5': ['description', 'describe', 'characters', 'length', 'explain'],
    'P-6': ['edit', 'change', 'delete', 'withdraw', 'update', 'modify', 'cancel', 'pending'],
    'P-7': ['approve', 'approval', 'approved', 'deny', 'denied', 'denial', 'reject',
            'rejected', 'comment', 'reverse', 'appeal', 'resubmit', 'decision', 'review'],
    'P-8': ['privacy', 'private', 'see', 'colleague', 'password', 'share', 'sign', 'login',
            'other', 'someone'],
    'P-9': ['receipt', 'receipts', 'foreign', 'currencies', 'cash', 'advance', 'mileage',
            'reimbursement', 'reimbursed', 'paid', 'payment', 'payout', 'refund'],
}

SECTION_HEADING = re.compile(r'^##\s+(P-\d+)\s+(.+?)\s*$')


@dataclass
class PolicySection:
    id: str
    title: str
    text: str

    def to_dict(self) -> dict:
        return {'id': self.id, 'title': self.title, 'text': self.text}


def _words(text: str) -> set:
    found = set()
    if re.search(r'\d', text):            # "Can I claim 12000?" is about amounts (P-3)
        found.update({'amount', 'limit'})
    for word in re.findall(r"[a-z]+", text.lower()):
        if word in STOPWORDS or len(word) < 3:
            continue
        found.add(word)
        if word.endswith('s') and len(word) > 3:   # crude singular: "receipts" -> "receipt"
            found.add(word[:-1])
    return found


class PolicyService:
    """Loads the policy once and answers keyword lookups against it."""

    def __init__(self, policy_path: Optional[str] = None):
        self.policy_path = policy_path or DEFAULT_POLICY_PATH
        self.sections = self._load(self.policy_path)

    @staticmethod
    def _load(path: str) -> List[PolicySection]:
        with open(path, encoding='utf-8') as f:
            lines = f.read().splitlines()
        sections, current = [], None
        for line in lines:
            match = SECTION_HEADING.match(line)
            if match:
                current = PolicySection(match.group(1), match.group(2), '')
                sections.append(current)
            elif current is not None and line.strip() and not line.startswith('---'):
                current.text = (current.text + ' ' + line.strip()).strip()
        if not sections:
            raise ValueError(f'No policy sections (## P-n Title) found in {path}')
        return sections

    def get(self, section_id: str) -> Optional[PolicySection]:
        return next((s for s in self.sections if s.id == section_id), None)

    def lookup(self, question: str, limit: int = 3) -> List[PolicySection]:
        """Return up to `limit` sections sharing keywords with the question, best first.

        An empty list means the policy does not cover the question.
        """
        question_words = _words(question or '')
        if not question_words:
            return []
        scored = []
        for index, section in enumerate(self.sections):
            section_words = _words(section.title + ' ' + section.text)
            section_words |= set(SECTION_KEYWORDS.get(section.id, []))
            score = len(question_words & section_words)
            if score > 0:
                scored.append((score, index, section))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [section for _, _, section in scored[:limit]]
