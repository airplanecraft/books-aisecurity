"""Compare two gateway decisions on fresh local desks.
Book: Chapter 13, section 13.4
Run: python solutions/ch13_stops.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch13"))
from policy import attempt

for change in ({"session": "expired"}, {"route": "unlisted"}):
    row = attempt("edit", ["action"], **change)
    print(row["entry"], row["exit"], row["received"], row["edition"])
