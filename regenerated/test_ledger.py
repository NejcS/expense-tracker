import tempfile
import unittest
from pathlib import Path

from ledger import Ledger


class LedgerUnitTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = Path(self._dir.name) / "expenses.json"
        self.ledger = Ledger(self.path)

    def test_save_format(self):
        self.ledger.add_expense("2024-03-01", "5", "food")
        self.assertEqual(
            self.path.read_text(encoding="utf-8"),
            '[\n  {\n    "id": 1,\n    "date": "2024-03-01",\n'
            '    "amount": "5.00",\n    "category": "food",\n    "note": ""\n  }\n]\n',
        )

    def test_invalid_inputs_raise_and_leave_file(self):
        bad = [
            ("2024-13-01", "5", "food"),
            ("2024-3-1", "5", "food"),
            ("2024-03-01", "abc", "food"),
            ("2024-03-01", "-1", "food"),
            ("2024-03-01", "1.234", "food"),
            ("2024-03-01", "NaN", "food"),
            ("2024-03-01", "5", "   "),
        ]
        for args in bad:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    self.ledger.add_expense(*args)
        self.assertFalse(self.path.exists())

    def test_id_is_max_plus_one(self):
        self.ledger.save([{"id": 7, "date": "2024-01-01", "amount": "1.00",
                           "category": "a", "note": ""}])
        self.assertEqual(self.ledger.add_expense("2024-01-02", "2", "a")["id"], 8)

    def test_remove_unknown_id_raises_and_leaves_file(self):
        self.ledger.add_expense("2024-03-01", "5", "food")
        before = self.path.read_text(encoding="utf-8")
        with self.assertRaises(ValueError) as ctx:
            self.ledger.remove_expense(9)
        self.assertIn("9", str(ctx.exception))
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

    def test_huge_exponent_amount_rejected(self):
        with self.assertRaises(ValueError):
            self.ledger.add_expense("2024-03-01", "1e100", "food")

    def test_amount_variants(self):
        self.assertEqual(self.ledger.add_expense("2024-01-02", "2.5", "a")["amount"], "2.50")
        self.assertEqual(self.ledger.add_expense("2024-01-02", "0.10", "a")["amount"], "0.10")


if __name__ == "__main__":
    unittest.main()
