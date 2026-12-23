"""Compare an unqualified reviewer with a qualified refusal.
Book: Chapter 11, section 11.4
Run: python solutions/ch11_cards.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch11"))
from execute import execute
from store import current, open_register, review, submit

for slot in ("D", "B"):
    db = open_register(":memory:")
    number = submit(db, "Jo")
    print(slot, review(db, number, slot, "refuse", current(db, number)), execute(db, number, "A"),
          db.execute("SELECT count(*) FROM receipt").fetchone()[0])
    db.close()
