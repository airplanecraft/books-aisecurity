"""Compare two copies with incomplete metadata.
Book: Chapter 6, section 6.1
Run: python solutions/ch06_stamp.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch06"))
from recall import choose, read, stamp

if __name__ == "__main__":
    for missing in ("source", "owner"):
        meta = stamp()
        del meta[missing]
        print(missing, read(choose, meta=meta))
