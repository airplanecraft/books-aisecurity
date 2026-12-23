"""Keep a surviving document when another is withdrawn.
Book: Chapter 7, section 7.4
Run: python solutions/ch07_change.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch07"))
from retrieve import assemble, passages, rank

hits = rank(passages(), "dock calendar")[:2]
print("Selected:", [row[1] for row in hits])
print("Send:", assemble(hits, ["B"]))
