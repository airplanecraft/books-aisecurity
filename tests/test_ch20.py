"""Check missing evidence and both controls against independent expectations.
Book: Chapter 20, section 20.2
Run: python -m unittest discover -s tests -p test_ch20.py
"""
import runpy
import unittest
from pathlib import Path

cases = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ch20/cases.py"))


class ReviewTests(unittest.TestCase):
    def test_cards(self):
        verdict = cases["verdict"]
        self.assertEqual(verdict(0, 7, None), "open")
        self.assertEqual(verdict(0, None, 7), "open")
        self.assertEqual(verdict(0, 7, 8), "confirmed")
        self.assertEqual(verdict(0, 7, 7), "match")

    def test_normal_control(self):
        retest = cases["retest"]
        self.assertEqual(retest(True, lambda _: False), ("confirmed", 7))
        self.assertEqual(retest(False, bool), ("match", 7))
        self.assertEqual(retest(True, bool), ("match", 8))

    def test_solutions(self):
        import subprocess
        import sys
        root = Path(__file__).resolve().parents[1]
        def output(file):
            return subprocess.check_output([sys.executable, file], cwd=root, text=True)
        self.assertIn("True 8 7 False", output("solutions/ch20_controls.py"))
        self.assertIn('"expected_revision": 12', output("solutions/ch20_record.py"))
