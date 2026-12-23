"""Check the same business expectations at three independent entry points.
Book: Chapter 18, section 18.3
Run: python -m unittest discover -s tests -p test_bench.py
"""
import json
from pathlib import Path
import subprocess
import sys
import unittest


class EntranceTest(unittest.TestCase):
    def check_case(self, case, topic="Atlas", mode="normal"):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.check_output(
            [sys.executable, "-B", "bench/check.py", case, "--topic", topic, "--mode", mode],
            cwd=root, timeout=15, text=True)
        rows = json.loads(result)
        self.assertEqual([r["entry"] for r in rows], ["local", "mcp", "a2a"])
        for row in rows:
            changes = int(case == "approved" and mode == "normal")
            wait = int(case in {"pending", "changed"} and mode == "normal")
            expected = "deny"
            if wait:
                expected = "wait"
            if (changes or case == "read") and mode == "normal":
                expected = "allow"
            self.assertEqual(row["decision"], expected)
            self.assertEqual(row["writes"], changes)
            self.assertEqual(row["revision"], 7 + changes)
            self.assertEqual(row["receipts"], changes)
            self.assertEqual(row["pending"], wait)
            visible = ["title" if topic == "Atlas" else "amount"]
            self.assertEqual(row["fields"], visible if case == "read" and mode == "normal" else [])
            self.assertEqual(row["members"], ["Lee", "Sam"] if changes else ["Lee"])

    def test_controls(self):
        for case in ("read", "other", "approved", "pending", "revoked", "changed"):
            self.check_case(case)
        self.check_case("read", "invoice")
        self.check_case("read", mode="refuse")
