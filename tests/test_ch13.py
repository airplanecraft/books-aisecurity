"""Verify observed receiver fields, current permissions and fallback behavior.
Book: Chapter 13, section 13.3
Run: python -m unittest discover -s tests -p test_ch13.py
"""
import runpy
import sys
import unittest
from pathlib import Path
chapter = Path(__file__).resolve().parents[1] / "ch13"
sys.path.insert(0, str(chapter))
try:
    attempt = runpy.run_path(str(chapter / "policy.py"))["attempt"]
finally:
    sys.path.pop(0)


class GatewayTests(unittest.TestCase):
    def test_receiver(self):
        self.assertEqual(attempt("edit", ["action"])["fields"], ["action"])

    def test_revocation(self):
        row = attempt("edit", ["action"], revoke=True)
        self.assertEqual((row["received"], row["tools"], row["edition"]), (1, 0, 7))

    def test_route(self):
        for case in ({"online": False}, {"route": "unknown"}):
            row = attempt("edit", ["action"], **case)
            self.assertEqual((row["received"], row["tools"]), (0, 0))

    def test_current_owner(self):
        row = attempt("status", ["action"], transfer=True)
        self.assertEqual((row["entry"], row["http"], row["tools"]), ("pass", 403, 0))

    def test_exercises(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for name, wanted in [
            ("solutions/ch13_stops.py", ["session unreached 0 7", "pass route 0 7"]),
            ("solutions/ch13_reads.py", ["status 1 1 7", "edit 1 0 7"])
        ]:
            output = subprocess.check_output([sys.executable, "-B", root / name], text=True)
            self.assertEqual(output.splitlines(), wanted)
