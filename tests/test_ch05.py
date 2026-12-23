"""Check the chapter five CLI in a disposable reader workspace.
Book: Chapter 5, section 5.6
Run: python -m unittest discover -s tests -p test_ch05.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHAPTER = Path(__file__).resolve().parents[1] / "ch05"


class FieldTests(unittest.TestCase):
    def test_reader_route(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            work = root / "work/05"
            shutil.copytree(CHAPTER / "start", work)
            def run(*args):
                return subprocess.run([sys.executable, CHAPTER / "run.py", *args],
                                      cwd=root, capture_output=True, text=True)
            self.assertEqual(run("demo").returncode, 0)
            self.assertNotEqual(run("build").returncode, 0)
            shutil.copy(CHAPTER / "views.py", work / "task.py")
            self.assertEqual(run("build").returncode, 0)
            (work / "card.txt").write_text("note")
            self.assertEqual(run("vary").returncode, 0)
            self.assertNotEqual(run("solo").returncode, 0)
            (work / "prediction.txt").write_text("received 8137 DISPLAY_DELAY")
            self.assertEqual(run("solo").returncode, 0)
            attachment = (work / "observation.json").read_bytes()
            self.assertEqual(json.loads(attachment)["source"], "solo-05")
            self.assertNotEqual(run("solo", "--variant").returncode, 0)
            (work / "review.txt").write_text("internal_id")
            self.assertEqual(run("solo", "--variant").returncode, 0)
            self.assertEqual((work / "observation.json").read_bytes(), attachment)

    def test_reference_solutions(self):
        for path in ("solutions/ch05_columns.py", "solutions/ch05_review.py"):
            subprocess.run([sys.executable, CHAPTER.parent / path], check=True)
