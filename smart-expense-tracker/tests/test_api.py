"""Unit tests for the Smart Expense Tracker REST API."""
import json
import os
import sys
import tempfile
import unittest

# Make sure the project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import src.expense_store as es_module
from src.app import app


class TestExpenseAPI(unittest.TestCase):

    def setUp(self):
        """Point the store at a fresh temp file for each test."""
        self.tmp = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
        self.tmp.close()
        es_module.DATA_FILE = self.tmp.name

        app.config['TESTING'] = True
        self.client = app.test_client()

    def tearDown(self):
        os.unlink(self.tmp.name)

    # ── helpers ────────────────────────────────────────────────────────────────

    def _add(self, payload):
        return self.client.post(
            '/api/expenses',
            data=json.dumps(payload),
            content_type='application/json'
        )

    # ── POST /api/expenses ─────────────────────────────────────────────────────

    def test_add_valid_expense(self):
        r = self._add({'title': 'Coffee', 'amount': 3.50, 'category': 'food'})
        self.assertEqual(r.status_code, 201)
        body = r.get_json()
        self.assertEqual(body['title'], 'Coffee')
        self.assertAlmostEqual(body['amount'], 3.50)
        self.assertIn('id', body)

    def test_add_missing_title(self):
        r = self._add({'amount': 5, 'category': 'food'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('title', r.get_json()['error'])

    def test_add_missing_amount(self):
        r = self._add({'title': 'Lunch', 'category': 'food'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('amount', r.get_json()['error'])

    def test_add_negative_amount(self):
        r = self._add({'title': 'Lunch', 'amount': -10, 'category': 'food'})
        self.assertEqual(r.status_code, 400)

    def test_add_zero_amount(self):
        r = self._add({'title': 'Free stuff', 'amount': 0, 'category': 'food'})
        self.assertEqual(r.status_code, 400)

    def test_add_invalid_category(self):
        r = self._add({'title': 'X', 'amount': 1, 'category': 'alien'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('category', r.get_json()['error'])

    def test_add_bad_date_format(self):
        r = self._add({'title': 'X', 'amount': 1, 'category': 'food', 'date': '01-01-2025'})
        self.assertEqual(r.status_code, 400)

    def test_add_no_body(self):
        r = self.client.post('/api/expenses', content_type='application/json')
        self.assertEqual(r.status_code, 400)

    # ── GET /api/expenses ──────────────────────────────────────────────────────

    def test_get_all_empty(self):
        r = self.client.get('/api/expenses')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json(), [])

    def test_get_all_returns_added(self):
        self._add({'title': 'Bus', 'amount': 1.5, 'category': 'transport'})
        self._add({'title': 'Meds', 'amount': 20, 'category': 'health'})
        r = self.client.get('/api/expenses')
        self.assertEqual(len(r.get_json()), 2)

    def test_filter_by_category(self):
        self._add({'title': 'Bus', 'amount': 1.5, 'category': 'transport'})
        self._add({'title': 'Taxi', 'amount': 8, 'category': 'transport'})
        self._add({'title': 'Meds', 'amount': 20, 'category': 'health'})
        r = self.client.get('/api/expenses?category=transport')
        data = r.get_json()
        self.assertEqual(len(data), 2)
        for e in data:
            self.assertEqual(e['category'], 'transport')

    def test_filter_case_insensitive(self):
        self._add({'title': 'Bus', 'amount': 1.5, 'category': 'transport'})
        r = self.client.get('/api/expenses?category=TRANSPORT')
        self.assertEqual(len(r.get_json()), 1)

    # ── DELETE /api/expenses/<id> ──────────────────────────────────────────────

    def test_delete_expense(self):
        added = self._add({'title': 'Book', 'amount': 15, 'category': 'education'}).get_json()
        r = self.client.delete(f'/api/expenses/{added["id"]}')
        self.assertEqual(r.status_code, 200)
        remaining = self.client.get('/api/expenses').get_json()
        self.assertEqual(remaining, [])

    def test_delete_nonexistent(self):
        r = self.client.delete('/api/expenses/does-not-exist')
        self.assertEqual(r.status_code, 404)

    # ── GET /api/expenses/summary ──────────────────────────────────────────────

    def test_summary_empty(self):
        r = self.client.get('/api/expenses/summary')
        body = r.get_json()
        self.assertEqual(body['overall'], 0)
        self.assertEqual(body['by_category'], {})

    def test_summary_values(self):
        self._add({'title': 'Coffee', 'amount': 3, 'category': 'food'})
        self._add({'title': 'Lunch', 'amount': 10, 'category': 'food'})
        self._add({'title': 'Bus', 'amount': 2, 'category': 'transport'})
        r = self.client.get('/api/expenses/summary')
        body = r.get_json()
        self.assertAlmostEqual(body['overall'], 15)
        self.assertAlmostEqual(body['by_category']['food'], 13)
        self.assertAlmostEqual(body['by_category']['transport'], 2)

    # ── GET /api/categories ────────────────────────────────────────────────────

    def test_categories_empty(self):
        r = self.client.get('/api/categories')
        self.assertEqual(r.get_json(), [])

    def test_categories_distinct(self):
        self._add({'title': 'A', 'amount': 1, 'category': 'food'})
        self._add({'title': 'B', 'amount': 2, 'category': 'food'})
        self._add({'title': 'C', 'amount': 3, 'category': 'health'})
        cats = self.client.get('/api/categories').get_json()
        self.assertEqual(sorted(cats), ['food', 'health'])


if __name__ == '__main__':
    unittest.main()
