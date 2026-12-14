import argparse
import sys
from datetime import date
from decimal import Decimal

from budget import Budget
from ledger import Ledger

DEFAULT_FILE = "expenses.json"


def _build_parser():
    parser = argparse.ArgumentParser(prog="expense_tracker.py")
    parser.add_argument("--file", default=DEFAULT_FILE, help="path of the expense file")
    commands = parser.add_subparsers(dest="command", required=True, metavar="{add,list,remove,report,total}")

    add = commands.add_parser("add", help="record an expense")
    add.add_argument("--amount", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--date")
    add.add_argument("--note", default="")

    list_cmd = commands.add_parser("list", help="print recorded expenses")
    list_cmd.add_argument("--category")

    remove = commands.add_parser("remove", help="delete an expense")
    remove.add_argument("id", type=int)

    report = commands.add_parser("report", help="print totals per category")
    report.add_argument("--month")

    total = commands.add_parser("total", help="print the sum of expense amounts")
    total.add_argument("--category")
    return parser


def _error(message):
    print("Error: " + message, file=sys.stderr)
    return 2


def _add(ledger, options):
    expense_date = options.date if options.date is not None else date.today().isoformat()
    try:
        expense = ledger.add_expense(expense_date, options.amount, options.category, options.note)
    except ValueError as error:
        return _error(str(error))
    print("Added expense #{id}: {amount} {category} on {date}".format(**expense))
    return 0


def _list(ledger, options):
    expenses = ledger.list_expenses() if options.category is None else ledger.list_expenses(options.category)
    if not expenses:
        print("No expenses recorded.")
        return 0
    for e in expenses:
        print(" | ".join(["#" + str(e["id"]), e["date"], e["amount"], e["category"], e["note"]]))
    return 0


def _remove(ledger, options):
    try:
        removed = ledger.remove_expense(options.id)
    except ValueError as error:
        return _error(str(error))
    print("Removed expense #{id}".format(**removed))
    return 0


def _report(ledger, options):
    budget = Budget(ledger)
    try:
        report = budget.summarize() if options.month is None else budget.summarize(options.month)
    except ValueError as error:
        return _error(str(error))
    if not report["categories"]:
        print("Nothing to report.")
        return 0
    for entry in report["categories"]:
        print("{category}: {total}".format(**entry))
    print("Total: " + report["total"])
    return 0


def _total(ledger, options):
    expenses = ledger.list_expenses() if options.category is None else ledger.list_expenses(options.category)
    total = sum((Decimal(e["amount"]) for e in expenses), Decimal(0))
    print(format(total.quantize(Decimal("0.01")), "f"))
    return 0


_HANDLERS = {"add": _add, "list": _list, "remove": _remove, "report": _report, "total": _total}


def run_cli(args):
    try:
        options = _build_parser().parse_args(list(args))
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2
    return _HANDLERS[options.command](Ledger(options.file), options)


if __name__ == "__main__":
    sys.exit(run_cli(sys.argv[1:]))
