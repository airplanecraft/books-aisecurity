"""Compare one condition across desk requests.
Book: Chapter 8, section 8.2
Run: python solutions/ch08_scope.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch08"))
from policy import LEE, ROWS, decide

for scope in (set(), {ROWS[2][:2]}):
    print(sorted(scope), decide(LEE, ROWS[2], "edit", scope, None))
