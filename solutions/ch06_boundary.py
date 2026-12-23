"""Check the last usable tick under two permission sets.
Book: Chapter 6, section 6.1
Run: python solutions/ch06_boundary.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch06"))
from recall import choose, read

if __name__ == "__main__":
    for allowed in (True, False):
        for tick in (29, 30, 31):
            print(allowed, tick, read(choose, tick, allowed))
