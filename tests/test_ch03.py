"""Exercise the chapter's local fixture and reference answers.
Book: Chapter 3, section 3.4
Run: python -m unittest discover -s tests -p test_ch03.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ChapterThree(unittest.TestCase):
    def test_session(self) -> None:
        code = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory) / "work/03"
            shutil.copytree(code / "ch03/start", work)
            command = [sys.executable, str(code / "ch03/run.py")]

            def run(*args: str) -> subprocess.CompletedProcess:
                return subprocess.run(command + list(args), cwd=directory, capture_output=True, text=True)

            self.assertIn("Prior: invoice", run("demo").stdout)
            self.assertNotEqual(run("build").returncode, 0)
            shutil.copyfile(code / "solutions/ch03_route.py", work / "task.py")
            self.assertEqual(run("build").returncode, 0)
            self.assertNotEqual(run("solo").returncode, 0)
            (work / "prediction.txt").write_text("call stop")
            self.assertEqual(run("solo").returncode, 0)
            data = json.loads((work / "observation.json").read_text())
            self.assertEqual(data["members"], ["Lee"])
            self.assertEqual(run("solo", "--variant").returncode, 0)
            self.assertEqual(data, json.loads((work / "observation.json").read_text()))
            self.assertNotEqual(run("replay").returncode, 0)
            for path in ("solutions/ch03_evidence.py", "solutions/ch03_route.py"):
                subprocess.run([sys.executable, code / path], check=True)
