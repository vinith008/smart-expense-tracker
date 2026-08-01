/* ── Smart Expense Tracker — frontend JS ─────────────────────────────────── */
'use strict';

const $ = id => document.getElementById(id);

// ── Helpers ──────────────────────────────────────────────────────────────────

function fmt(amount) {
  return '₹' + Number(amount).toFixed(2);
}

function badge(cat) {
  return `<span class="badge badge-${cat}">${cat}</span>`;
}

function setMsg(text, ok) {
  const el = $('formMsg');
  el.textContent = text;
  el.className = 'form-msg ' + (ok ? 'ok' : 'fail');
  if (text) setTimeout(() => { el.textContent = ''; el.className = 'form-msg'; }, 3000);
}

// ── Render summary cards ──────────────────────────────────────────────────────

async function loadSummary() {
  const r = await fetch('/api/expenses/summary');
  const { overall, by_category } = await r.json();
  $('totalSpent').textContent = fmt(overall);

  // Remove old category cards (keep first card — total)
  const grid = $('summaryGrid');
  [...grid.querySelectorAll('.card--cat')].forEach(c => c.remove());

  for (const [cat, total] of Object.entries(by_category)) {
    const card = document.createElement('div');
    card.className = 'card card--cat';
    card.innerHTML = `<span class="card-label">${cat}</span>
                      <span class="card-value">${fmt(total)}</span>`;
    grid.appendChild(card);
  }
}

// ── Render expense table ──────────────────────────────────────────────────────

async function loadExpenses() {
  const cat = $('filterCategory').value;
  const url = cat ? `/api/expenses?category=${encodeURIComponent(cat)}` : '/api/expenses';
  const r = await fetch(url);
  const expenses = await r.json();

  const tbody = $('expenseBody');

  if (!expenses.length) {
    tbody.innerHTML = '<tr class="empty-row"><td colspan="6">No expenses found.</td></tr>';
    return;
  }

  // Sort newest first
  expenses.sort((a, b) => (b.date || '').localeCompare(a.date || ''));

  tbody.innerHTML = expenses.map(e => `
    <tr data-id="${e.id}">
      <td>${e.date || '—'}</td>
      <td><strong>${escHtml(e.title)}</strong></td>
      <td>${badge(e.category)}</td>
      <td class="right">${fmt(e.amount)}</td>
      <td style="color:var(--ink-soft);font-size:13px">${escHtml(e.note || '')}</td>
      <td>
        <button class="btn--delete" onclick="deleteExpense('${e.id}')" title="Delete">✕</button>
      </td>
    </tr>
  `).join('');
}

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// ── Add expense ───────────────────────────────────────────────────────────────

async function addExpense() {
  const payload = {
    title:    $('title').value.trim(),
    amount:   parseFloat($('amount').value),
    category: $('category').value,
    date:     $('date').value || undefined,
    note:     $('note').value.trim() || undefined,
  };

  // Basic client-side validation
  if (!payload.title)       return setMsg('Title is required.', false);
  if (!payload.amount || payload.amount <= 0) return setMsg('Amount must be > 0.', false);
  if (!payload.category)    return setMsg('Please select a category.', false);

  const r = await fetch('/api/expenses', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  if (r.ok) {
    setMsg('Expense added!', true);
    // Clear form
    ['title', 'amount', 'note'].forEach(id => $(id).value = '');
    $('category').value = '';
    $('date').value = '';
    await refresh();
  } else {
    const { error } = await r.json();
    setMsg(error || 'Something went wrong.', false);
  }
}

// ── Delete expense ────────────────────────────────────────────────────────────

async function deleteExpense(id) {
  if (!confirm('Delete this expense?')) return;
  const r = await fetch(`/api/expenses/${id}`, { method: 'DELETE' });
  if (r.ok) {
    await refresh();
  } else {
    alert('Could not delete expense.');
  }
}

// ── Full refresh ──────────────────────────────────────────────────────────────

async function refresh() {
  await Promise.all([loadSummary(), loadExpenses()]);
}

// ── Event wiring ──────────────────────────────────────────────────────────────

$('addBtn').addEventListener('click', addExpense);
$('refreshBtn').addEventListener('click', refresh);
$('filterCategory').addEventListener('change', loadExpenses);

// Default date to today
$('date').value = new Date().toISOString().slice(0, 10);

// Initial load
refresh();
