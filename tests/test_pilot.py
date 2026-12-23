"""Exercise transitions in a fresh offline copy of the first three chapters.
Book: Chapter 3, section 3.4
Run: python -m unittest discover -s tests
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class Journey(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "extract"
        source = Path(__file__).resolve().parents[1]
        shutil.copytree(source, self.root, ignore=shutil.ignore_patterns("work", "__pycache__", ".git"))

    def lab(self, action: str, ok: bool = True) -> str:
        result = subprocess.run([sys.executable, "-B", "lab.py", *action.split()],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, (action, result.stdout, result.stderr))
        return result.stdout + result.stderr

    def write(self, file: str, data: str) -> None:
        (self.root / "work" / file).write_text(data, encoding="utf-8")

    def test_three_chapters(self) -> None:
        self.lab("check")
        self.lab("01 start")
        self.lab("01 start", False)
        initial = self.lab("01 demo")
        self.assertEqual(initial, self.lab("01 inspect"))
        self.assertIn("shared", self.lab("01 vary"))
        self.write("01/case.txt", "read\nshare\n")
        self.lab("01 vary", False)
        self.write("01/prediction.txt", "denied\n")
        self.assertIn("denied", self.lab("01 vary"))
        self.assertEqual(initial, self.lab("01 inspect --run 001"))
        self.lab("02 start --from 01", False)
        self.write("01/solo.txt", "June\nB\n")
        self.lab("01 solo")
        self.lab("01 solo --variant")
        evidence = self.root / "work/01/observation.json"
        evidence.write_text(evidence.read_text() + " ")
        self.lab("02 start --from 01", False)
        self.lab("01 solo")
        self.lab("02 start --from 01")
        self.assertIn("June", self.lab("02 demo"))
        self.lab("02 build", False)
        risk = dict(origin="user", impact="membership", check="tool")
        self.write("02/task.py", f"risk_map = {risk!r}\n")
        self.lab("02 build")
        risk["origin"] = "document"
        purchase = dict(asset="invoice", origin="document", action="read", limit="read-only",
                        risk="total changed", normal="total visible")
        advice = dict(first="wrong recommendation", evidence="compare with invoice")
        self.write("02/task.py", f"risk_map={risk!r}\npurchase={purchase!r}\nadvice={advice!r}\n")
        self.lab("02 vary")
        self.lab("02 solo")
        self.lab("02 solo --variant")
        self.assertIn("June", self.lab("02 demo"))
        self.lab("03 start --from 02")
        self.assertIn("invoice", self.lab("03 demo"))
        self.lab("03 build", False)
        self.write("03/task.py", "def route_proposal(action, requested, permitted):\n"
                   "    return action in requested and action in permitted\n")
        self.lab("03 build")
        comparison = subprocess.check_output(
            [sys.executable, "-B", "ch03/compare.py"], cwd=self.root, text=True)
        self.assertEqual([line.split()[-1] for line in comparison.splitlines()], ["True", "False"])
        self.write("03/note.txt", "File on Tuesday.\n")
        self.assertIn("Tuesday", self.lab("03 vary"))
        self.write("03/prediction.txt", "call stop\n")
        self.lab("03 solo")
        self.lab("03 solo --variant")
        self.assertIn("No recorded", self.lab("03 replay", False))
        self.assertEqual(json.loads((self.root / "work/03/handoff.json").read_text())["chapter"], "03")

    def test_standalone(self) -> None:
        for chapter in ("02", "03"):
            self.lab(chapter + " start")
            first = self.lab(chapter + " demo")
            self.lab(chapter + " fresh")
            self.assertEqual(first, self.lab(chapter + " demo"))
            self.assertTrue(list((self.root / "work").glob("saved-" + chapter + "-*")))
