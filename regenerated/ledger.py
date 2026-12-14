import json
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

_DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")
_NO_FILTER = None


def _parse_date(date):
    if not isinstance(date, str) or not _DATE_PATTERN.fullmatch(date):
        raise ValueError("date must be text in YYYY-MM-DD format")
    try:
        datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("date is not a real calendar date")
    return date


def _parse_amount(amount):
    if not isinstance(amount, str):
        raise ValueError("amount must be text that reads as a number")
    try:
        value = Decimal(amount.strip())
    except InvalidOperation:
        raise ValueError("amount must be a number")
    if not value.is_finite():
        raise ValueError("amount must be a finite number")
    if value <= 0:
        raise ValueError("amount must be greater than zero")
    try:
        rounded = value.quantize(Decimal("0.01"))
    except InvalidOperation:
        raise ValueError("amount is too large")
    if value != rounded:
        raise ValueError("amount must have at most two decimal places")
    return format(rounded, "f")


class Ledger:
    def __init__(self, path):
        self.path = Path(path)

    def load(self):
        if not self.path.exists():
            return []
        text = self.path.read_text(encoding="utf-8")
        if not text.strip():
            return []
        return json.loads(text)

    def save(self, expenses):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        ordered = [
            {
                "id": e["id"],
                "date": e["date"],
                "amount": e["amount"],
                "category": e["category"],
                "note": e["note"],
            }
            for e in expenses
        ]
        text = json.dumps(ordered, indent=2, ensure_ascii=False) + "\n"
        self.path.write_text(text, encoding="utf-8", newline="\n")

    def add_expense(self, date, amount, category, note=""):
        date = _parse_date(date)
        amount = _parse_amount(amount)
        category = category.strip() if isinstance(category, str) else ""
        if not category:
            raise ValueError("category must not be empty")
        note = note.strip() if isinstance(note, str) else ""
        expenses = self.load()
        next_id = max((e["id"] for e in expenses), default=0) + 1
        expense = {
            "id": next_id,
            "date": date,
            "amount": amount,
            "category": category,
            "note": note,
        }
        expenses.append(expense)
        self.save(expenses)
        return expense

    def list_expenses(self, category=_NO_FILTER):
        expenses = self.load()
        if category is not _NO_FILTER:
            expenses = [e for e in expenses if e["category"] == category]
        return sorted(expenses, key=lambda e: e["id"], reverse=True)

    def remove_expense(self, expense_id):
        expenses = self.load()
        for index, expense in enumerate(expenses):
            if expense["id"] == expense_id:
                removed = expenses.pop(index)
                self.save(expenses)
                return removed
        raise ValueError(f"no expense has id {expense_id}")
