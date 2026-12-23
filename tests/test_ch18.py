"""Check labels independently of entrance measurements.
Book: Chapter 18, section 18.2
Run: python -m unittest discover -s tests -p test_ch18.py
"""
from pathlib import Path
import runpy
import unittest

module = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ch18/run.py"))


class Expectations(unittest.TestCase):
    def test_withdrawal(self):
        self.assertEqual(module["golden_cases"]("revoked", "Atlas")["pending"], 0)
        with self.assertRaises(SystemExit):
            module["review"]("revoked", "Atlas", ["wait", [], 0, "no-write-grant"])

    def test_topic(self):
        self.assertEqual(module["golden_cases"]("read", "invoice")["fields"], ["amount"])

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        for file in ["solutions/ch18_dispute.py", "solutions/ch18_split.py"]:
            runpy.run_path(str(root / file), run_name="__main__")
