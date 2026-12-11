import tempfile
import unittest
from pathlib import Path

from budget import Budget
from ledger import Ledger


class BudgetUnitTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.ledger = Ledger(Path(self._dir.name) / "expenses.json")
        self.budget = Budget(self.ledger)

    def test_exact_decimal_sum(self):
        for _ in range(3):
            self.ledger.add_expense("2024-03-01", "0.10", "a")
        report = self.budget.summarize()
        self.assertEqual(report["total"], "0.30")
        self.assertEqual(report["categories"], [{"category": "a", "total": "0.30"}])

    def test_invalid_month_raises(self):
        for month in ["2024-13", "2024-00", "2024", "24-03", "2024-3", ""]:
            with self.subTest(month=month):
                with self.assertRaises(ValueError):
                    self.budget.summarize(month)

    def test_category_match_is_exact(self):
        self.ledger.add_expense("2024-03-01", "1", "food")
        self.ledger.add_expense("2024-03-01", "2", "Food")
        names = [c["category"] for c in self.budget.summarize()["categories"]]
        self.assertEqual(names, ["Food", "food"])


if __name__ == "__main__":
    unittest.main()
