"""Compare membership under two permission levels.
Book: Chapter 1, section 1.3
Run: python solutions/ch01_ex1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch01"))
from evidence import display, evaluate

for level in ("edit", "read"):
    print(level, display(evaluate(level, "share")))
