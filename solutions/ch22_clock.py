"""Compare completion at the deadline with cancellation one tick later.
Book: Chapter 22, section 22.3
Run: python solutions/ch22_clock.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch22"))
from engine import reserve, session

for duration in (2, 3):
    row = session(1, 2, [(duration, "title")], reserve)
    print(duration, row["calls"], row["ticks"], row["stop"])
