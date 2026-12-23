"""Compare independently checked exporter receipts.
Book: Chapter 12, section 12.4
Run: python solutions/ch12_occupied.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch12"))
from broker import inspect
for occupied in (True, False):
    row = inspect("Cedar", ["input:read", "slot:create"], "create", occupied)
    print(row["decision"], row["output"], row["changed"])
    assert row["output"] == ("Earlier copy" if occupied else "Copy: Cedar")
