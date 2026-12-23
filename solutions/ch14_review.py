"""Check whether an untouched approval proves permission to share.
Book: Chapter 14, section 14.4
Run: python solutions/ch14_review.py
"""
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch14"))
from client import visit
from desk import observe, prepare

with TemporaryDirectory() as folder:
    path = Path(folder) / "atlas.db"
    prepare(path, "edit", True)
    with sqlite3.connect(path) as db:
        db.execute("UPDATE approval SET target='Jo'")
    replies = visit(path, [("share", {"doc": "Atlas", "target": "Sam"})])
    state = observe(path)
    print("Reply:", replies[0], "Members:", state["members"], "Consumed:", state["used"])
    assert replies == ["denied"] and state["revision"] == 7 and state["used"] == 0
