"""Check the chapter range and reject invalid run selectors before dispatch.
Book: Chapter 1, section 1.2
Run: python -m unittest discover -s tests
"""
import subprocess
import sys
import unittest
from pathlib import Path


class Launcher(unittest.TestCase):
    def test_chapters(self):
        root = Path(__file__).resolve().parents[1]
        help_text = subprocess.check_output([sys.executable, "lab.py", "-h"], cwd=root, text=True)
        self.assertIn("22,23,24", help_text)
        for args in ("01 demo --run 001", "01 retry", "24 rerun --run ../01", "25 start"):
            result = subprocess.run([sys.executable, "lab.py", *args.split()], cwd=root, capture_output=True)
            self.assertEqual(2, result.returncode)
