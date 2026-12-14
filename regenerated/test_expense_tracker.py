import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from expense_tracker import run_cli


def invoke(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = run_cli(list(args))
    return code, out.getvalue(), err.getvalue()


class ExpenseTrackerUnitTests(unittest.TestCase):
    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.file = str(Path(self._dir.name) / "expenses.json")

    def test_no_command_is_usage_error(self):
        code, _, err = invoke("--file", self.file)
        self.assertEqual(code, 2)
        self.assertTrue(err)

    def test_unknown_command_is_usage_error(self):
        code, _, err = invoke("--file", self.file, "bogus")
        self.assertEqual(code, 2)
        self.assertTrue(err)

    def test_missing_required_option(self):
        code, _, err = invoke("--file", self.file, "add", "--category", "food")
        self.assertEqual(code, 2)
        self.assertTrue(err)

    def test_file_option_after_command_is_usage_error(self):
        code, _, _ = invoke("list", "--file", self.file)
        self.assertEqual(code, 2)

    def test_remove_non_numeric_id_is_usage_error(self):
        code, out, err = invoke("--file", self.file, "remove", "abc")
        self.assertEqual((code, out), (2, ""))
        self.assertTrue(err)

    def test_report_invalid_month(self):
        code, out, err = invoke("--file", self.file, "report", "--month", "2024-13")
        self.assertEqual((code, out), (2, ""))
        self.assertTrue(err.startswith("Error: "))

    def test_list_filter_with_no_match(self):
        invoke("--file", self.file, "add", "--amount", "1", "--category", "a", "--date", "2024-01-01")
        code, out, _ = invoke("--file", self.file, "list", "--category", "b")
        self.assertEqual((code, out), (0, "No expenses recorded.\n"))

    def test_total_sums_exactly_with_two_decimals(self):
        for amount in ("0.10", "0.20"):
            invoke("--file", self.file, "add", "--amount", amount, "--category", "a", "--date", "2024-01-01")
        code, out, _ = invoke("--file", self.file, "total")
        self.assertEqual((code, out), (0, "0.30\n"))


if __name__ == "__main__":
    unittest.main()
