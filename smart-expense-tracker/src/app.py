from flask import Flask, jsonify, request, render_template
from src.expense_store import ExpenseStore
from src.validators import validate_expense
import os

app = Flask(
    __name__,
    template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'),
    static_folder=os.path.join(os.path.dirname(__file__), '..', 'static')
)

store = ExpenseStore()

# ── Frontend ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# ── API endpoints ─────────────────────────────────────────────────────────────

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Return all expenses, optionally filtered by category."""
    category = request.args.get('category', '').strip().lower()
    expenses = store.get_all()
    if category:
        expenses = [e for e in expenses if e['category'].lower() == category]
    return jsonify(expenses), 200


@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add a new expense."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body must be valid JSON.'}), 400

    error = validate_expense(data)
    if error:
        return jsonify({'error': error}), 400

    expense = store.add(data)
    return jsonify(expense), 201


@app.route('/api/expenses/<expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense by ID."""
    deleted = store.delete(expense_id)
    if not deleted:
        return jsonify({'error': f'Expense {expense_id!r} not found.'}), 404
    return jsonify({'message': f'Expense {expense_id!r} deleted.'}), 200


@app.route('/api/expenses/summary', methods=['GET'])
def summary():
    """Return overall and per-category totals."""
    expenses = store.get_all()
    totals = {}
    for e in expenses:
        cat = e['category']
        totals[cat] = round(totals.get(cat, 0) + e['amount'], 2)
    overall = round(sum(totals.values()), 2)
    return jsonify({'overall': overall, 'by_category': totals}), 200


@app.route('/api/categories', methods=['GET'])
def categories():
    """Return the distinct categories present in the store."""
    cats = sorted({e['category'] for e in store.get_all()})
    return jsonify(cats), 200


if __name__ == '__main__':
    app.run(debug=True)
