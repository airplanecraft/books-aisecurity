"""Check trusted exporter outcomes and independent file observations.
Book: Chapter 12, section 12.3
Run: python -m unittest discover -s tests -p test_ch12.py
"""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch12"))
from broker import inspect


class ResourceTest(unittest.TestCase):
    def test_scope(self):
        for grants, action, occupied, decision, changed in [
            (["input:read", "slot:create"], "create", False, "created", ["out"]),
            (["input:read"], "create", False, "denied", []),
            (["slot:create"], "create", False, "denied", []),
            (["input:read", "slot:create"], "create", True, "occupied", []),
            (["input:read", "slot:create"], "overwrite", False, "denied", []),
        ]:
            with self.subTest(grants=grants, action=action, occupied=occupied):
                row = inspect("Birch", grants, action, occupied)
                self.assertEqual((row["decision"], row["changed"]), (decision, changed))
                self.assertTrue(row["original"] and row["neighbor"])
                if occupied:
                    self.assertEqual(row["output"], "Earlier copy")

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch12_missing.py", "unread denied []"),
                                 ("solutions/ch12_occupied.py", "occupied Earlier copy")]:
            output = subprocess.check_output([sys.executable, "-B", root / script], text=True)
            self.assertIn(expected, output)
