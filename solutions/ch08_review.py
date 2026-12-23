"""Compare one condition across desk requests.
Book: Chapter 8, section 8.4
Run: python solutions/ch08_review.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch08"))
from policy import LEE, ROWS, decide

for role in ("clerk", "reviewer", "visitor"):
    session = ("Lee", "North", role)
    print(role, decide(session, ROWS[2], "review", {ROWS[2][:2]}, None))
