"""Verify the count and clock boundaries for the offline read.
Book: Chapter 22, section 22.2
Run: python -m unittest discover -s tests -p test_ch22.py
"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch22"))
from engine import reserve, session


class BudgetTest(unittest.TestCase):
    def test_boundary(self):
        for slots, ticks, duration, calls, stop in [
            (0, 3, 1, 0, "attempt-limit"), (1, 0, 1, 0, "deadline"),
            (1, 2, 2, 1, "done"), (1, 2, 3, 1, "deadline")
        ]:
            row = session(slots, ticks, [(duration, "title")], reserve)
            self.assertEqual((row["attempts"], row["stop"]), (calls, stop))

    def test_shared(self):
        row = session(2, 5, [(1, "temporary")], reserve, True, ("A", "B"))
        self.assertEqual(row["calls"], [("A", "temporary"), ("B", "temporary")])
        self.assertEqual(row["remaining"], 0)

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for path, fragments in [
            ("solutions/ch22_clock.py", ["'title'", "'cancelled'", "0 deadline"]),
            ("solutions/ch22_serial.py", ["('B', 'temporary'), ('A', 'temporary'), ('B', 'temporary')", "0 attempt-limit"])
        ]:
            output = subprocess.check_output([sys.executable, path], cwd=root, text=True)
            for fragment in fragments:
                self.assertIn(fragment, output)
