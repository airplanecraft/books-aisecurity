"""Check a stale writer against an existing receipt.
Book: Chapter 10, section 10.4
Run: python solutions/ch10_stale.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch10"))
from store import apply_once, create, snapshot

db = create(":memory:")
for ticket in ("T1","T2","T1"):
    try:
        print(ticket,apply_once(db,("North","Lee"),ticket,dict(doc="Atlas",member="Rae",rev=7)))
    except ValueError as error:
        print(ticket,error)
    print(snapshot(db,"Atlas"))
