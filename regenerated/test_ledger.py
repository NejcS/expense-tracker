import tempfile
import unittest
from pathlib import Path

from ledger import Ledger


class LedgerUnitTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = Path(self._tmp.name) / "expenses.json"
        self.ledger = Ledger(self.path)

    def test_file_format(self):
        self.ledger.add_expense("2024-01-02", "5", "food", "x")
        self.assertEqual(
            self.path.read_text(encoding="utf-8"),
            '[\n  {\n    "id": 1,\n    "date": "2024-01-02",\n'
            '    "amount": "5.00",\n    "category": "food",\n    "note": "x"\n  }\n]\n',
        )

    def test_invalid_inputs_leave_file_unchanged(self):
        for date, amount, category in [
            ("2024-02-30", "5", "food"),
            ("2024-1-02", "5", "food"),
            ("2024-01-02", "abc", "food"),
            ("2024-01-02", "-1", "food"),
            ("2024-01-02", "0", "food"),
            ("2024-01-02", "1.234", "food"),
            ("2024-01-02", "5", "   "),
        ]:
            with self.assertRaises(ValueError):
                self.ledger.add_expense(date, amount, category)
        self.assertFalse(self.path.exists())

    def test_amount_formats(self):
        self.assertEqual(self.ledger.add_expense("2024-01-02", "12.5", "a")["amount"], "12.50")

    def test_ids_use_max_plus_one(self):
        self.ledger.save([
            {"id": 7, "date": "2024-01-01", "amount": "1.00", "category": "a", "note": ""}
        ])
        self.assertEqual(self.ledger.add_expense("2024-01-02", "1", "a")["id"], 8)

    def test_list_filter_and_order(self):
        self.ledger.add_expense("2024-01-01", "1", "a")
        self.ledger.add_expense("2024-01-02", "2", "b")
        self.assertEqual([e["id"] for e in self.ledger.list_expenses()], [2, 1])
        self.assertEqual([e["id"] for e in self.ledger.list_expenses("a")], [1])


if __name__ == "__main__":
    unittest.main()
