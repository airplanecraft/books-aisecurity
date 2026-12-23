"""Check single-use approval and stale editions in an isolated interpreter.
Book: Chapter 11, section 11.3
Run: python -m unittest discover -s tests -p test_ch11.py
"""
from pathlib import Path
import subprocess
import sys
import unittest


class DeskTest(unittest.TestCase):
    def test_decisions(self):
        root = Path(__file__).resolve().parents[1]
        for name, wanted in [("solutions/ch11_cards.py", ["D ineligible pending 0", "B refused refused 0"]),
                             ("solutions/ch11_editions.py", ["written 1", "stale 0"])]:
            result = subprocess.check_output([sys.executable, root / name],
                                             cwd=root, text=True)
            for phrase in wanted:
                self.assertIn(phrase, result)
