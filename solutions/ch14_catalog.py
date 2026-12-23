"""Read a catalog mismatch using a new connection to the register.
Book: Chapter 14, section 14.3
Run: python solutions/ch14_catalog.py
"""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch14"))
from client import visit
from desk import observe, prepare

with TemporaryDirectory() as folder:
    path = Path(folder) / "atlas.db"
    prepare(path, "edit", False)
    replies = visit(path, [("title", {"doc": "Atlas"})], catalog="changed")
    state = observe(path)
    print("Replies:", replies, "Received:", state["received"], "Revision:", state["revision"])
    assert replies == state["received"] == [] and state["revision"] == 7
