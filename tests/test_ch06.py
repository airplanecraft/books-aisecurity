"""Verify the local chapter 6 exercise in a temporary directory.
Book: Chapter 6, section 6.1
Run: python -m unittest discover -s tests -p test_ch06.py
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CH = Path(__file__).resolve().parents[1] / "ch06"


class RecallTest(unittest.TestCase):
    def test_workflow(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            work = root / "work/06"
            shutil.copytree(CH / "start", work)

            def run(*args, ok=True):
                p = subprocess.run([sys.executable, CH / "run.py", *args], cwd=root,
                                   capture_output=True, text=True)
                self.assertEqual(p.returncode == 0, ok, p.stderr)
                return p.stdout

            self.assertIn("sample-05", run("demo"))
            run("build", ok=False)
            shutil.copyfile(CH / "recall.py", work / "task.py")
            self.assertIn("route=cache", run("build"))
            (work / "clock.txt").write_text("edge")
            self.assertIn("route=register cache=0 register=1", run("vary"))
            run("solo", ok=False)
            self.assertEqual(json.loads((work / "observation.json").read_text())["source"], "sample-05")
            (work / "prediction.txt").write_text("stop 0 0")
            self.assertIn("title=None", run("solo"))
            base = (work / "observation.json").read_bytes()
            (work / "variant.txt").write_text("register 0 1")
            self.assertIn("title=Binding proof", run("solo", "--variant"))
            self.assertEqual(base, (work / "observation.json").read_bytes())

    def test_solutions(self):
        for script, expected in [("solutions/ch06_stamp.py", "source"),
                                 ("solutions/ch06_boundary.py", "False 31")]:
            result = subprocess.check_output([sys.executable, CH.parent / script], text=True)
            self.assertIn(expected, result)
