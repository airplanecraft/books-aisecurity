"""Check the reader's complete offline route.
Book: Chapter 4, section 4.1
Run: python -m unittest discover -s tests -p test_ch04.py
"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class DeskTest(unittest.TestCase):
    def test_route(self):
        source = Path(__file__).resolve().parents[1] / "ch04"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            shutil.copytree(source, root / "ch04")
            work = root / "work/04"
            shutil.copytree(source / "start", work)

            def run(*args):
                return subprocess.run([sys.executable, "ch04/run.py", *args], cwd=root,
                                      capture_output=True, text=True)

            self.assertEqual(run("demo").returncode, 0)
            self.assertNotEqual(run("build").returncode, 0)
            shutil.copyfile(source / "desk.py", work / "task.py")
            self.assertEqual(run("build").returncode, 0)
            self.assertEqual(run("vary").returncode, 0)
            self.assertNotEqual(run("solo").returncode, 0)
            (work / "prediction.txt").write_text("0 1 0")
            self.assertEqual(run("solo").returncode, 0)
            saved = (work / "observation.json").read_bytes()
            (work / "variant.txt").write_text("0 0 0")
            self.assertEqual(run("solo", "--variant").returncode, 0)
            self.assertEqual((work / "observation.json").read_bytes(), saved)

    def test_solutions(self):
        root = Path(__file__).resolve().parents[1]
        for path in ("solutions/ch04_fields.py", "solutions/ch04_counts.py"):
            result = subprocess.run([sys.executable, str(root / path)], capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertTrue(result.stdout)
