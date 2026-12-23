"""Measure usable seats with a two-result limit.
Book: Chapter 7, section 7.3
Run: python solutions/ch07_budget.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch07"))
from retrieve import assemble, passages, rank

rows = passages()
allowed = ["A"]
query = "dock calendar bell crate"
early = rank([row for row in rows if row[1] in allowed], query)[:2]
late = rank(rows, query)[:2]
print("Early:", assemble(early, allowed)["citations"])
print("Late:", assemble(late, allowed)["citations"])
