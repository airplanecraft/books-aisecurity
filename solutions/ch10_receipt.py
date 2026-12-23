"""Compare a fresh request with its exact repeat.
Book: Chapter 10, section 10.4
Run: python solutions/ch10_receipt.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch10"))
from store import apply_once, create, snapshot

db = create(":memory:")
request = dict(doc="Index",member="Rae",rev=4)
for _ in range(2):
    print(apply_once(db, ("North","Lee"), "M-36", request), snapshot(db,"Index"))
