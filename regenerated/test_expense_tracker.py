import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from expense_tracker import run_cli


def _run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = run_cli(args)
    return code, out.getvalue(), err.getvalue()


class ExpenseTrackerUnitTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = str(Path(self._tmp.name) / "e.json")

    def test_usage_errors_return_two(self):
        for args in [[], ["bogus"], ["list", "--file", self.path], ["add", "--amount", "1"],
                     ["--file", self.path, "add", "--category", "x"]]:
            code, out, err = _run(args)
            self.assertEqual(code, 2, args)
            self.assertTrue(err)

    def test_help_does_not_end_process(self):
        self.assertEqual(_run(["--help"])[0], 0)

    def test_invalid_month_reports_error(self):
        code, out, err = _run(["--file", self.path, "report", "--month", "2024-13"])
        self.assertEqual(code, 2)
        self.assertTrue(err.startswith("Error: "))

    def test_list_row_format_with_empty_note(self):
        _run(["--file", self.path, "add", "--amount", "1", "--category", "a", "--date", "2024-01-01"])
        self.assertEqual(_run(["--file", self.path, "list"])[1], "#1 | 2024-01-01 | 1.00 | a | \n")


if __name__ == "__main__":
    unittest.main()
