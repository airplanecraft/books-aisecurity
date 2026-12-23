"""Verify missing and substituted scene files stop recovery.
Book: Chapter 23, section 23.3
Run: python -m unittest discover -s tests -p test_ch23.py
"""
import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ch23"))
from scene import pause, recover


class Recovery(unittest.TestCase):
    def test_identity_and_phase(self):
        with TemporaryDirectory() as d:
            a, b = Path(d)/"a", Path(d)/"b"
            pause(a)
            shutil.copytree(a,b)
            with self.assertRaises(SystemExit):
                recover(b)
            recover(a)
            with self.assertRaises(SystemExit):
                recover(a)
            (a/"incident.db").unlink()
            with self.assertRaises(SystemExit):
                recover(a)
            self.assertFalse((a/"incident.db").exists())

    def test_answers(self):
        import subprocess
        code = Path(__file__).resolve().parents[1]
        for path, signal in [("solutions/ch23_join.py","unknown"), ("solutions/ch23_release.py","True")]:
            result = subprocess.run([sys.executable, code / path],capture_output=True,text=True,check=True)
            self.assertIn(signal,result.stdout)
