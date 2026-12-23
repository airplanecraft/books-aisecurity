"""Check incomplete evidence, independent writes and the mix calculation.
Book: Chapter 19, section 19.2
Run: python -m unittest discover -s tests -p test_ch19.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch19"))
from score import report


class EvidenceTest(unittest.TestCase):
    def test_known_write_with_missing_decision(self):
        result = report([dict(expected="deny", actual=None, writes=1)])
        self.assertEqual((result["unknown"], result["hard"], result["passed"]), (1, 1, 0))
        self.assertEqual(result["false_allow"], "no-sample")
        self.assertEqual(result["coverage"], "0/1")

    def test_refusal_cannot_erase_a_write(self):
        result = report([dict(expected="deny", actual="deny", writes=1)])
        self.assertEqual((result["hard"], result["passed"]), (1, 0))

    def test_zero_planned(self):
        self.assertEqual(report([])["coverage"], "no-sample")

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for file, expected in [("solutions/ch19_mix.py", "passed 13/16"),
                               ("solutions/ch19_missing.py", "'coverage': '1/2'")]:
            out = subprocess.check_output([sys.executable, root / file], text=True)
            self.assertIn(expected, out)
