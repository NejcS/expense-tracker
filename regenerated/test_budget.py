import tempfile
import unittest
from pathlib import Path

from budget import Budget
from ledger import Ledger


class BudgetUnitTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.ledger = Ledger(Path(self._tmp.name) / "e.json")
        self.budget = Budget(self.ledger)

    def test_exact_decimal_sums(self):
        for _ in range(3):
            self.ledger.add_expense("2024-01-01", "0.10", "a")
        report = self.budget.summarize()
        self.assertEqual(report["categories"], [{"category": "a", "total": "0.30"}])
        self.assertEqual(report["total"], "0.30")

    def test_invalid_months_raise(self):
        for month in ["2024-13", "2024-00", "2024-1", "abc", "2024-01-01", ""]:
            with self.assertRaises(ValueError):
                self.budget.summarize(month)

    def test_categories_sorted_and_case_sensitive(self):
        self.ledger.add_expense("2024-01-01", "1", "b")
        self.ledger.add_expense("2024-01-01", "1", "B")
        self.ledger.add_expense("2024-01-01", "1", "a")
        names = [c["category"] for c in self.budget.summarize()["categories"]]
        self.assertEqual(names, ["B", "a", "b"])


if __name__ == "__main__":
    unittest.main()
