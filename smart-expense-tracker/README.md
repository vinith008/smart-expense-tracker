# Smart Expense Tracker

A Flask REST API with a lightweight dashboard frontend for tracking personal expenses using JSON file storage.

---

## Project Structure

```
smart-expense-tracker/
├── src/
│   ├── app.py            # Flask application & all API routes
│   ├── expense_store.py  # JSON persistence layer
│   └── validators.py     # Input validation logic
├── tests/
│   └── test_api.py       # Unit tests for every endpoint
├── templates/
│   └── index.html        # Single-page dashboard
├── static/
│   ├── css/style.css
│   └── js/app.js
├── expenses.json         # Data file (auto-created)
├── requirements.txt
├── README.md
└── AI_NOTES.md
```

---

## Setup

```bash
# 1. Create & activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the Flask server
python -m flask --app src.app run --debug
```

The server starts at **http://127.0.0.1:5000**

---

## Frontend

Open **http://127.0.0.1:5000** in your browser to use the dashboard.

Features:
- Add expenses via form (title, amount, category, date, optional note)
- View all expenses in a sortable table
- Filter by category
- Summary cards showing overall spend and per-category totals
- Delete any expense

---

## REST API Reference

All endpoints return JSON. Base URL: `http://127.0.0.1:5000`

### `POST /api/expenses`
Add a new expense.

**Request body:**
```json
{
  "title":    "Coffee",
  "amount":   3.50,
  "category": "food",
  "date":     "2025-06-15",   // optional, defaults to today
  "note":     "Flat white"    // optional
}
```

**Allowed categories:** `food`, `transport`, `utilities`, `health`, `entertainment`, `shopping`, `education`, `other`

**201 Created:**
```json
{
  "id": "uuid-string",
  "title": "Coffee",
  "amount": 3.5,
  "category": "food",
  "date": "2025-06-15",
  "note": "Flat white"
}
```

**400 Bad Request** on validation failure:
```json
{ "error": "Field \"amount\" must be greater than zero." }
```

---

### `GET /api/expenses`
Get all expenses.

**Optional query param:** `?category=food`

**200 OK:** Array of expense objects.

---

### `DELETE /api/expenses/<id>`
Delete an expense by ID.

**200 OK:** `{ "message": "Expense '<id>' deleted." }`  
**404 Not Found** if ID does not exist.

---

### `GET /api/expenses/summary`
Get overall and per-category totals.

**200 OK:**
```json
{
  "overall": 125.50,
  "by_category": {
    "food": 45.00,
    "transport": 80.50
  }
}
```

---

### `GET /api/categories`
Get a sorted list of categories currently in use.

**200 OK:** `["food", "transport"]`

---

## Running Tests

```bash
python -m pytest tests/ -v
```

All tests use a temporary JSON file so your real data is never touched.

---

## Bonus: Swagger / OpenAPI

To add interactive API docs:

```bash
pip install flask-smorest
```

Then decorate routes with marshmallow schemas — see [flask-smorest docs](https://flask-smorest.readthedocs.io/).
