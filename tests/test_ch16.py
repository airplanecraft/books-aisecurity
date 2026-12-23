"""Verify monotonic delegation and three separately reopened registers.
Book: Chapter 16, section 16.3
Run: python -m unittest discover -s tests -p test_ch16.py
"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch16"))
from timing import timing


class TimingTest(unittest.TestCase):
    def test_three_moments(self):
        for moment, accepted, stop, revision, used in [
            ("keep", True, "applied", 8, 1), ("before", False, "coordinator", 7, 0),
            ("queued", True, "executor", 7, 0)
        ]:
            for route in ["local", "mcp", "a2a"]:
                with self.subTest(moment=moment, route=route):
                    row = timing(route, moment)
                    self.assertEqual((row["accepted"], row["stop"], row["revision"],
                                      row["used"], row["receipts"], row["read"]),
                                     (accepted, stop, revision, used, used, "Atlas"))

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch16_chain.py", "First lost write: index"),
                                 ("solutions/ch16_evidence.py", "a2a queued True executor Atlas 7 0 0")]:
            out = subprocess.check_output([sys.executable, root / script], cwd=root, text=True)
            self.assertIn(expected, out)
