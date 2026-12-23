"""Verify company, scope, action and owner decisions on fixed rows.
Book: Chapter 8, section 8.4
Run: python -m unittest discover -s tests -p test_ch08.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch08"))
from policy import LEE, ROWS, decide


class DeskTest(unittest.TestCase):
    def test_borrowed_and_owned_rows(self):
        scope = {r[:2] for r in ROWS}
        for loan, expected in [
            (("Lee", ("North", "17")), ["allow-loan", "deny-company", "allow-owner"]),
            (None, ["deny-owner", "deny-company", "allow-owner"]),
        ]:
            self.assertEqual([decide(LEE, r, "read", scope, loan) for r in ROWS], expected)

    def test_loan_limits(self):
        row = ROWS[0]
        loan = ("Lee", row[:2])
        self.assertEqual(decide(LEE, row, "edit", {row[:2]}, loan), "deny-owner")
        self.assertEqual(decide(LEE, row, "read", set(), loan), "deny-task")
        self.assertEqual(decide(LEE, row, "review", {row[:2]}, loan), "deny-role")

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch08_scope.py", ["deny-task", "allow-owner"]),
                                 ("solutions/ch08_review.py", ["deny-role", "allow-owner", "deny-role"])]:
            rows = subprocess.check_output([sys.executable, root / script], text=True).splitlines()
            self.assertEqual([row.split()[-1] for row in rows], expected)
