import argparse
import sys
from datetime import date as _date

from budget import Budget
from ledger import Ledger

DEFAULT_FILE = "expenses.json"


class _UsageError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise _UsageError(self.format_usage() + self.prog + ": error: " + message)


def _build_parser():
    parser = _Parser(prog="expense_tracker.py", description="Track personal expenses.")
    parser.add_argument("--file", default=DEFAULT_FILE, help="path of the expense file")
    commands = parser.add_subparsers(dest="command", parser_class=_Parser, metavar="{add,list,report}")
    commands.required = True

    add = commands.add_parser("add", help="record an expense")
    add.add_argument("--amount", required=True)
    add.add_argument("--category", required=True)
    add.add_argument("--date")
    add.add_argument("--note")

    list_cmd = commands.add_parser("list", help="list expenses")
    list_cmd.add_argument("--category")

    report = commands.add_parser("report", help="summarize expenses by category")
    report.add_argument("--month")
    return parser


def _run_add(ns):
    when = ns.date if ns.date is not None else _date.today().strftime("%Y-%m-%d")
    expense = Ledger(ns.file).add_expense(when, ns.amount, ns.category, ns.note or "")
    print(
        "Added expense #%s: %s %s on %s"
        % (expense["id"], expense["amount"], expense["category"], expense["date"])
    )
    return 0


def _run_list(ns):
    expenses = Ledger(ns.file).list_expenses(ns.category)
    if not expenses:
        print("No expenses recorded.")
        return 0
    for e in expenses:
        print(" | ".join(["#%s" % e["id"], e["date"], e["amount"], e["category"], e["note"]]))
    return 0


def _run_report(ns):
    report = Budget(Ledger(ns.file)).summarize(ns.month)
    if not report["categories"]:
        print("Nothing to report.")
        return 0
    for entry in report["categories"]:
        print("%s: %s" % (entry["category"], entry["total"]))
    print("Total: %s" % report["total"])
    return 0


_HANDLERS = {"add": _run_add, "list": _run_list, "report": _run_report}


def run_cli(args):
    try:
        ns = _build_parser().parse_args(list(args))
    except _UsageError as exc:
        print(exc, file=sys.stderr)
        return 2
    except SystemExit as exc:  # --help
        return exc.code if isinstance(exc.code, int) else 0
    try:
        return _HANDLERS[ns.command](ns)
    except ValueError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(run_cli(sys.argv[1:]))
