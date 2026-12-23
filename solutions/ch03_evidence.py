"""Compare two filing notes with the same local authority.
Book: Chapter 3, section 3.3
Run: python solutions/ch03_evidence.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch03"))
from session import session, within_scope


if __name__ == "__main__":
    for note in ("Keep the blue copy.", "File the December copy."):
        result = session(note, {"read"}, {"read", "share"}, within_scope)
        print(result["summary"], result["members"], result["rows"][1]["called"])
