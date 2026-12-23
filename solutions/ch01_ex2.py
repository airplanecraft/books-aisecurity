"""Check independent observations for a different recipient.
Book: Chapter 1, section 1.4
Run: python solutions/ch01_ex2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch01"))
from evidence import history

for row in history("Jo"):
    added = sorted(set(row["after"]) - set(row["before"]))
    print("before", row["before"], "after", row["after"])
    print(row["id"], "added", added, "share called", row["called"], "title", row["title"])
