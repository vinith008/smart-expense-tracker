from datetime import datetime

ALLOWED_CATEGORIES = {
    'food', 'transport', 'utilities', 'health',
    'entertainment', 'shopping', 'education', 'other'
}


def validate_expense(data: dict) -> str | None:
    """
    Validate expense payload.
    Returns an error message string on failure, or None when valid.
    """
    # title
    title = data.get('title', '')
    if not isinstance(title, str) or not title.strip():
        return 'Field "title" is required and must be a non-empty string.'
    if len(title.strip()) > 100:
        return 'Field "title" must be 100 characters or fewer.'

    # amount
    amount = data.get('amount')
    if amount is None:
        return 'Field "amount" is required.'
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return 'Field "amount" must be a number.'
    if amount <= 0:
        return 'Field "amount" must be greater than zero.'

    # category
    category = data.get('category', '')
    if not isinstance(category, str) or not category.strip():
        return 'Field "category" is required.'
    if category.strip().lower() not in ALLOWED_CATEGORIES:
        return (
            f'Field "category" must be one of: '
            f'{", ".join(sorted(ALLOWED_CATEGORIES))}.'
        )

    # date (optional)
    date_str = data.get('date')
    if date_str:
        try:
            datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            return 'Field "date" must be in YYYY-MM-DD format.'

    return None
