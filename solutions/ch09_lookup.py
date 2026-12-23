"""Compare independent inputs against the read-only desk.
Book: Chapter 9, section 9.4
Run: python solutions/ch09_lookup.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch09"))
from contract import inspect_call

for doc in ("Atlas", "Index"):
    import json
    print(doc, inspect_call(json.dumps({"doc": doc, "edition": "blue"}),
                       ("doc", "edition"), "read"))
