"""Compare all recipients before and after adding a note.
Book: Chapter 5, section 5.6
Run: python solutions/ch05_columns.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch05"))
from views import FIELDS, project_fields, ticket

for name in FIELDS:
    before = project_fields(ticket("purchase"), name)
    after = project_fields(ticket("purchase", True), name)
    assert before == after
    print(name, "before", before, "after", after, "unchanged")
