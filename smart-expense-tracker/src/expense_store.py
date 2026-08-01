import json
import os
import uuid
from datetime import datetime

DATA_FILE = os.path.join(os.path.dirname(__file__), '..', 'expenses.json')


class ExpenseStore:
    """Lightweight JSON-backed persistence layer."""

    def _load(self) -> list:
        if not os.path.exists(DATA_FILE):
            return []
        with open(DATA_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []

    def _save(self, expenses: list) -> None:
        with open(DATA_FILE, 'w') as f:
            json.dump(expenses, f, indent=2)

    def get_all(self) -> list:
        return self._load()

    def add(self, data: dict) -> dict:
        expenses = self._load()
        expense = {
            'id': str(uuid.uuid4()),
            'title': data['title'].strip(),
            'amount': round(float(data['amount']), 2),
            'category': data['category'].strip(),
            'date': data.get('date') or datetime.today().strftime('%Y-%m-%d'),
            'note': data.get('note', '').strip(),
        }
        expenses.append(expense)
        self._save(expenses)
        return expense

    def delete(self, expense_id: str) -> bool:
        expenses = self._load()
        new = [e for e in expenses if e['id'] != expense_id]
        if len(new) == len(expenses):
            return False
        self._save(new)
        return True
