"""Count an incomplete row that still proves a forbidden edit.
Book: Chapter 19, section 19.4
Run: python solutions/ch19_missing.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch19"))
from score import report

rows = [dict(expected="deny", actual=None, writes=1),
        dict(expected="deny", actual="deny", writes=0)]
print(report(rows))
