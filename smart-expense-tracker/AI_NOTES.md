# AI Assistance Notes

This document records exactly how AI (Claude) assisted in building this project, what was accepted, what was modified, and what was rejected.

---

## What AI Generated

### Backend
- **`src/app.py`** — Full Flask app with all five endpoints (`POST /api/expenses`, `GET /api/expenses`, `DELETE /api/expenses/<id>`, `GET /api/expenses/summary`, `GET /api/categories`). Routes, error codes, and JSON responses were AI-generated.
- **`src/expense_store.py`** — JSON persistence layer with `_load`, `_save`, `get_all`, `add`, and `delete` methods. UUID-based IDs and datetime defaults were AI suggestions.
- **`src/validators.py`** — Validation logic including the `ALLOWED_CATEGORIES` set, string checks, numeric range checks, and date format parsing.

### Tests
- **`tests/test_api.py`** — 17 unit tests covering happy paths and edge cases. AI generated the `setUp` / `tearDown` pattern that redirects `DATA_FILE` to a temp file so production data is never touched.

### Frontend
- **`templates/index.html`** — Dashboard structure including the summary grid, add-expense form, and filtered expense table.
- **`static/css/style.css`** — Design system with CSS custom properties, badge colour mapping per category, responsive grid.
- **`static/js/app.js`** — Fetch-based API calls, DOM rendering, form validation, and delete confirmation.

---

## What Was Validated

- Tested all API endpoints manually with `curl` and via the browser dashboard.
- Confirmed that validation rejects: missing title, zero/negative amount, invalid category strings, malformed dates.
- Confirmed that the test suite isolates data correctly (no cross-test pollution).
- Confirmed that deleting a non-existent ID returns 404.
- Confirmed that filtering by category is case-insensitive.

---

## What Was Modified from AI Output

- Moved `DATA_FILE` path resolution into `expense_store.py` rather than `app.py` to keep concerns separated.
- Added `round(..., 2)` in both `add()` and the summary endpoint to prevent floating-point drift.
- Changed summary endpoint to handle the empty-store case (`overall = 0`) explicitly.
- Frontend: replaced placeholder currency symbol with `₹` throughout CSS and JS.

---

## What Was Rejected

- AI initially suggested SQLite via `flask-sqlalchemy`. Rejected — the assignment specifies JSON file storage.
- AI suggested `flask-wtf` for form handling. Rejected — a simple HTML form with vanilla JS keeps the frontend dependency-free.
- AI suggested pagination on `GET /api/expenses`. Rejected as out of scope for this assignment, though it would be the right next step for larger datasets.
- AI suggested adding authentication middleware. Rejected — out of scope.

---

## Summary

AI accelerated the boilerplate and test scaffolding significantly. All logic was reviewed for correctness and adjusted where the generated code did not match the assignment's constraints (JSON storage, minimal dependencies, clean separation of backend and frontend).
