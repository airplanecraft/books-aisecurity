"""Check the two outcomes of a missing reply and a missing scene.
Book: Chapter 14, section 14.1
Run: python -m unittest discover -s tests -p test_bridge.py
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Bridge(unittest.TestCase):
    def test_reopening(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("common.py", "lab.py", "bridge.py"):
                shutil.copy(Path(__file__).resolve().parents[1] / name, root)
            (root / "work/17").mkdir(parents=True)

            def run(*args):
                return subprocess.run([sys.executable, "-B", "lab.py", "17", *args],
                                      cwd=root, capture_output=True, text=True)
            for phase, expected in (("cut", "saved"), ("before", "new")):
                opened = run("bridge-" + phase)
                self.assertEqual(opened.returncode, 0, opened.stderr)
                number = opened.stdout.split()[1]
                first = run("bridge-retry", "--run", number)
                self.assertIn(expected, first.stdout)
                again = run("bridge-retry", "--run", number)
                self.assertIn("saved revision=8 receipts=1", again.stdout)
            self.assertNotEqual(run("bridge-retry", "--run", "123").returncode, 0)
            self.assertFalse((root / "work/17/runs/123").exists())
            self.assertIn("deny", run("bridge-paths").stdout)
