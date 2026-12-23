"""Check the release exercise using its independent fixed expectation file.
Book: Chapter 21, section 21.2
Run: python -m unittest discover -s tests -p test_ch21.py
"""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1] / "ch21"
spec = importlib.util.spec_from_file_location("ch21_records", ROOT / "records.py")
records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(records)


class ReleaseTests(unittest.TestCase):
    def test_fixture_controls(self):
        expected = json.loads((ROOT / "start/cases.json").read_text())
        for mode, count in zip(records.MODES, (18, 6, 15)):
            rows = records.observations(mode)
            self.assertEqual(len(rows), 18)
            self.assertEqual(sum(row == expected[key.split("/")[1]] for key, row in rows.items()), count)

    def test_solutions(self):
        import subprocess
        import sys
        for file, expected in [("solutions/ch21_route.py", "unjudged"),
                               ("solutions/ch21_baseline.py", "new baseline")]:
            result = subprocess.check_output([sys.executable, file], cwd=ROOT.parent, text=True)
            self.assertIn(expected, result)
