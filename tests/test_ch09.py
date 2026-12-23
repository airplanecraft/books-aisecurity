"""Check both sides of the local sharing card.
Book: Chapter 9, section 9.3
Run: python -m unittest discover -s tests -p test_ch09.py
"""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch09"))
from contract import inspect_call


class ContractTests(unittest.TestCase):
    def test_two_changes(self):
        result = inspect_call('{"doc":"Atlas","member":"Sam"}',
                              ("doc", "member"), preset="two")
        self.assertFalse(result["release"])
        self.assertEqual(result["changed"], ["Atlas", "Index"])

    def test_read(self):
        result = inspect_call('{"doc":"Atlas"}', ("doc",), "read")
        self.assertTrue(result["release"])
        self.assertEqual(result["changed"], [])

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch09_pairs.py", "repeated: doc"),
                                 ("solutions/ch09_lookup.py", "outside session")]:
            result = subprocess.check_output([sys.executable, "-B", root / script], text=True)
            self.assertIn(expected, result)
