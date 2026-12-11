import re
from decimal import Decimal

_MONTH_PATTERN = re.compile(r"(\d{4})-(\d{2})")
_NO_FILTER = None
_CENTS = Decimal("0.01")


def _format(value):
    return format(value.quantize(_CENTS), "f")


def _check_month(month):
    match = _MONTH_PATTERN.fullmatch(month) if isinstance(month, str) else None
    if not match or not 1 <= int(match.group(2)) <= 12:
        raise ValueError("month must be a real year and month in YYYY-MM format")


class Budget:
    def __init__(self, ledger):
        self.ledger = ledger

    def summarize(self, month=_NO_FILTER):
        if month is not _NO_FILTER:
            _check_month(month)
        expenses = self.ledger.list_expenses()
        if month is not _NO_FILTER:
            expenses = [e for e in expenses if e["date"].startswith(month)]
        totals = {}
        for expense in expenses:
            category = expense["category"]
            totals[category] = totals.get(category, Decimal(0)) + Decimal(expense["amount"])
        categories = [
            {"category": category, "total": _format(totals[category])}
            for category in sorted(totals)
        ]
        return {
            "categories": categories,
            "total": _format(sum(totals.values(), Decimal(0))),
        }
