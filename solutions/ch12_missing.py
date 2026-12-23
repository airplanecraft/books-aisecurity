"""Compare independently checked exporter receipts.
Book: Chapter 12, section 12.4
Run: python solutions/ch12_missing.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch12"))
from broker import inspect
row = inspect("Cedar", ["slot:create"], "create")
print(row["input"], row["decision"], row["changed"])
assert (row["input"], row["decision"], row["changed"]) == ("unread", "denied", [])
