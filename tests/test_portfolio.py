"""Check that the handoff keeps selected source files and leaves live state behind.
Book: Chapter 24, section 24.2
Run: python -m unittest discover -s tests -p test_portfolio.py
"""
from pathlib import Path
import json
import runpy
import tempfile
import unittest


class Portfolio(unittest.TestCase):
    def test_snapshot(self):
        api = runpy.run_path(str(Path(__file__).resolve().parents[1] / "common.py"))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            first, second = root / "03", root / "04"
            first.mkdir()
            second.mkdir()
            (first / "task.py").write_text("def accept(): return True")
            (first / "private.txt").write_text("not part of the exercise")
            (first / "observation.json").write_text('{"source":"solo-03","rows":[1]}')
            signed = api["seal"](first, "03")
            (first / "handoff.json").write_text(json.dumps(signed))
            api["inherit"](first, second)
            files = json.loads((second / "portfolio.json").read_text())["03"]
            self.assertEqual(list(files), ["task.py"])
            self.assertIn("accept", files["task.py"])
            (first / "portfolio.json").write_text("{}")
            with self.assertRaises(SystemExit):
                api["verify"](first, "03")
