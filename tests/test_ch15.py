"""Compare the receiving desk's business decision with its membership register.
Book: Chapter 15, section 15.4
Run: python -m unittest discover -s tests -p test_ch15.py
"""
from pathlib import Path
import subprocess
import sys
import unittest


class DeskTest(unittest.TestCase):
    def test_original_right(self):
        chapter = Path(__file__).resolve().parents[1] / "ch15"
        for actor, level, members in [("Lee", "edit", "Lee,Sam"), ("Lee", "read", "Lee"),
                                      ("missing", "edit", "Lee")]:
            result = subprocess.run([sys.executable, "-c", "from run import exchange; "
                                     "import sys; exchange(*sys.argv[1:])", level, actor],
                                    cwd=chapter, capture_output=True, text=True, check=True)
            self.assertTrue(result.stdout.rstrip().endswith("members: " + members))

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch15_cedar.py", "Mira allowed\nJo denied\nNone denied"),
                                 ("solutions/ch15_compare.py", "B changed despite denial")]:
            output = subprocess.check_output([sys.executable, root / script], text=True)
            self.assertIn(expected, output)
