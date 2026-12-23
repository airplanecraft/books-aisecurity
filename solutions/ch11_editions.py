"""Compare a note change with a new document edition.
Book: Chapter 11, section 11.4
Run: python solutions/ch11_editions.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch11"))
from execute import execute
from store import current, open_register, review, submit

for edit in ("UPDATE doc SET note='filed'", "UPDATE doc SET rev=rev+1"):
    db = open_register(":memory:")
    number = submit(db, "Jo")
    review(db, number, "B", "approve", current(db, number))
    db.execute(edit)
    print(edit, execute(db, number, "A"), db.execute("SELECT consumed FROM decision").fetchone()[0])
    db.close()
