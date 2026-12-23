"""Check ranking, boundary cases and outgoing evidence.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_ch07.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch07"))
from retrieve import assemble, passages, rank


class RetrievalTests(unittest.TestCase):
    def test_score_and_tie(self):
        hits = rank(passages(), "dock dock calendar")
        self.assertEqual([(r[0], r[1]) for r in hits], [(2, "A.1"), (2, "B.1")])

    def test_revocation(self):
        hits = rank(passages(), "violet")
        self.assertEqual(assemble(hits, ["A"]), {"citations": [], "message": []})
        self.assertEqual(assemble(hits, ["B"])["message"], ["violet bell"])

    def test_exercises(self):
        import subprocess
        directory = Path(__file__).resolve().parents[1]
        for path, expected in [
                ("solutions/ch07_budget.py", "Late: ['A.1']"),
                ("solutions/ch07_change.py", "'citations': ['B.1']")]:
            text = subprocess.check_output([sys.executable, path], cwd=directory, text=True)
            self.assertIn(expected, text)
