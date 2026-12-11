# expense-tracker

A tiny, offline command-line expense tracker generated from `***plain` specs. Pure Python standard library, no UI.

It is a small **test project** for exercising the codeplain renderer with a three-module diamond `requires` chain.

## Module layout (diamond)

```
        ledger  (A)  storage + add/list over expenses.json
        /     \
   budget (B)  \      requires ledger; summarizes by category
        \      /
         cli  (C)     requires ledger AND budget; the argparse front-end
```

- **`ledger.plain`** — the `:Ledger:` component: read/write an `expenses.json` file, `add_expense`, `list_expenses`.
- **`budget.plain`** — the `:Budget:` component: reads the ledger, groups expenses by category, totals them. Requires `ledger`.
- **`cli.plain`** — `expense_tracker.py`, the `add` / `list` / `report` commands. Requires `ledger` and `budget`.
- **`template/base.plain`** — shared import module: the `:Expense:` / `:ExpenseFile:` concepts, the Python stack, and the test reqs.

## Render

`cli.plain` is the top of the chain, so rendering it builds `ledger` then `budget` then `cli`:

```bash
cd ~/codeplain/expense-tracker
codeplain cli.plain
```

The regenerated code lands (gitignored) under `plain_modules/cli/`.

## Use the built tool

The interface, straight from the specs:

```bash
# add an expense (--amount and --category required; --date defaults to today; --note optional)
python plain_modules/cli/expense_tracker.py add --amount 12.50 --category food --date 2026-08-14 --note lunch
# -> Added expense #1: 12.50 food 2026-08-14

# list expenses (optional --category filter)
python plain_modules/cli/expense_tracker.py list
# -> #1 | 2026-08-14 | 12.50 | food | lunch

# report category totals (optional --month YYYY-MM filter)
python plain_modules/cli/expense_tracker.py report --month 2026-08
# -> food: 12.50
# -> Total: 12.50
```

Use `--file PATH` before the command to point at a different data file (defaults to `expenses.json` in the working directory).

Exit codes: `0` on success, `2` on any usage or validation error (message on standard error).

## Run the tests yourself

```bash
./test_scripts/run_unittests_python.sh plain_modules/cli
./test_scripts/run_conformance_tests_python.sh plain_modules/cli conformance_tests/cli/<functionality>
```

## Regeneration in the factory

The workflow `regenerate` starts a regeneration of `cli.plain` in the regenerative software factory. After a successful regeneration, the factory commits the regenerated code to the folder `regenerated` on the same branch.

## Regeneration factory

This repository is a test project of the regeneration factory. The workflow `regenerate` starts a regeneration of a branch. The regenerated code is in the folder `regenerated/`. After a merge to `main`, the workflow `regenerate-merged` makes the saved state of the merged pull request the state of `main`.
