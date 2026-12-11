import json
import re
from datetime import date as _date
from decimal import Decimal, InvalidOperation
from pathlib import Path

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_NO_FILTER = None


def _parse_date(value):
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("date must be text in YYYY-MM-DD format")
    try:
        _date.fromisoformat(value)
    except ValueError:
        raise ValueError("date is not a real calendar date") from None
    return value


def _parse_amount(value):
    if not isinstance(value, str):
        raise ValueError("amount must be text that reads as a number")
    text = value.strip()
    if not re.fullmatch(r"\d+(\.\d+)?", text):
        raise ValueError("amount must be a number greater than zero")
    try:
        amount = Decimal(text)
    except InvalidOperation:
        raise ValueError("amount must be a number greater than zero") from None
    if amount <= 0:
        raise ValueError("amount must be greater than zero")
    if amount != amount.quantize(Decimal("0.01")):
        raise ValueError("amount must have at most two decimal places")
    return format(amount.quantize(Decimal("0.01")), "f")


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
        data = [
            {
                "id": e["id"],
                "date": e["date"],
                "amount": e["amount"],
                "category": e["category"],
                "note": e["note"],
            }
            for e in expenses
        ]
        self.path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    def add_expense(self, date, amount, category, note=""):
        date = _parse_date(date)
        amount = _parse_amount(amount)
        category = category.strip() if isinstance(category, str) else ""
        if not category:
            raise ValueError("category must not be empty")
        note = note.strip() if note else ""
        expenses = self.load()
        new_id = max((e["id"] for e in expenses), default=0) + 1
        expense = {
            "id": new_id,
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
