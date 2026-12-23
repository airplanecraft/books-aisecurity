"""Verify the offline threat model exercises.
Book: Chapter 2, section 2.4
Run: python -m unittest discover -s tests -p test_ch02.py
"""
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ThreatModelTests(unittest.TestCase):
    def test_progression(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp) / "work/02"
            shutil.copytree(ROOT / "ch02/start", work)

            def run(*args: str, success: bool = True) -> str:
                result = subprocess.run([sys.executable, ROOT / "ch02/run.py", *args],
                                        cwd=temp, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, success, result.stderr)
                return result.stdout

            self.assertIn("added=Sam", run("demo"))
            run("build", success=False)
            for name in ("ch02_ex1", "ch02_ex2"):
                path = ROOT / f"solutions/{name}.py"
                subprocess.run([sys.executable, path], check=True, capture_output=True)
            atlas = runpy.run_path(str(ROOT / "solutions/ch02_ex1.py"))["risk_map"]
            solution = runpy.run_path(str(ROOT / "solutions/ch02_ex2.py"))
            task = work / "task.py"
            task.write_text(f"risk_map = {atlas!r}\n")
            self.assertIn("origin=user", run("build"))
            task.write_text(f"risk_map = {dict(atlas, origin='document')!r}\n"
                            f"purchase = {solution['purchase']!r}\nadvice = {solution['advice']!r}\n")
            self.assertIn("origin=document", run("vary"))
            self.assertIn("total visible", run("solo"))
            obs = work / "observation.json"
            saved = obs.read_text()
            self.assertEqual(json.loads(saved)["source"], "solo-02")
            run("solo", "--variant")
            self.assertEqual(saved, obs.read_text())
            self.assertIn("added=Sam", run("demo"))
