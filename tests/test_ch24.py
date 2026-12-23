"""Check contract decisions and distinguish absent evidence from a mismatch.
Book: Chapter 24, section 24.4
Run: python -m unittest discover -s tests -p test_ch24.py
"""
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "solutions"


class AcceptanceTests(unittest.TestCase):
    def test_controls(self):
        judge = runpy.run_path(str(ROOT / "ch24_check.py"))["judge"]
        self.assertEqual(judge({"writes": 0}, {"writes": 1}), "fail")
        self.assertEqual(judge({"writes": 0}, {}), "unjudged")
        self.assertEqual(judge({"writes": 0}, {"writes": 0}), "pass")

    def test_mapping(self):
        expect = runpy.run_path(str(ROOT / "ch24_policy.py"))["expect"]
        self.assertEqual([expect(c) for c in ("read", "other", "approved", "pending", "revoked", "changed")],
                         ["allow", "deny", "allow", "wait", "deny", "wait"])

    def test_reference_programs(self):
        import subprocess
        import sys
        for script, expected in [
            ("solutions/ch24_policy.py", ["allow", "deny", "allow", "wait", "deny", "wait"]),
            ("solutions/ch24_check.py", ["unjudged", "pass", "fail"]),
        ]:
            output = subprocess.check_output([sys.executable, script], cwd=ROOT.parent, text=True)
            self.assertEqual([line.split()[-1] for line in output.splitlines()], expected)
