import re
from decimal import Decimal

_MONTH_RE = re.compile(r"^(\d{4})-(\d{2})$")
_CENT = Decimal("0.01")


def _format(amount):
    return format(amount.quantize(_CENT), "f")


class Budget:
    def __init__(self, ledger):
        self.ledger = ledger

    def summarize(self, month=None):
        if month is not None:
            match = _MONTH_RE.match(month) if isinstance(month, str) else None
            if not match or not 1 <= int(match.group(2)) <= 12 or int(match.group(1)) < 1:
                raise ValueError("month must be a real year and month in YYYY-MM format")
        expenses = self.ledger.list_expenses()
        if month is not None:
            expenses = [e for e in expenses if e["date"].startswith(month)]
        totals = {}
        for expense in expenses:
            totals[expense["category"]] = totals.get(expense["category"], Decimal("0")) + Decimal(
                expense["amount"]
            )
        categories = [
            {"category": name, "total": _format(totals[name])} for name in sorted(totals)
        ]
        return {
            "categories": categories,
            "total": _format(sum(totals.values(), Decimal("0"))),
        }
