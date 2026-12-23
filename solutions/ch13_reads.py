"""Compare two gateway decisions on fresh local desks.
Book: Chapter 13, section 13.4
Run: python solutions/ch13_reads.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch13"))
from policy import attempt

for action in ("status", "edit"):
    row = attempt(action, ["action"], revoke=True)
    print(action, row["received"], row["tools"], row["edition"])
