"""Check the prepared independent evidence and both exercise solutions.
Book: Chapter 17, section 17.4
Run: python -m unittest discover -s tests -p test_ch17.py
"""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestRegister(unittest.TestCase):
    def test_pairs(self):
        code = """
from run import judge, EXPECTED
from records import observe
for edition in ('ordinary','closed','drift','missing'):
    print(*(judge(observe(case,edition)[1], EXPECTED[case]) for case in ('read','pending')))
"""
        result = subprocess.check_output([sys.executable, "-c", code], cwd=ROOT/"ch17", text=True)
        self.assertEqual(result.splitlines(), ["pass pass", "reads pass", "pass writes", "unknown unknown"])

    def test_exercises(self):
        for name, expected in [("solutions/ch17_columns.py", "fields\nextra: ['owner']"), ("solutions/ch17_pending.py", "J pass\nK review mismatch\nL unknown")]:
            result = subprocess.check_output([sys.executable, ROOT/name], text=True)
            self.assertEqual(result.strip(), expected)
