"""Compare independent inputs against the read-only desk.
Book: Chapter 9, section 9.4
Run: python solutions/ch09_pairs.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch09"))
from contract import inspect_call

for raw in ('{"doc":"Atlas","doc":"Atlas"}', '{"doc":"Atlas","desk":"North"}'):
    print(inspect_call(raw, ("doc",), "read"))
