"""Trace three serial reservations with alternating assistants.
Book: Chapter 22, section 22.4
Run: python solutions/ch22_serial.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch22"))
from engine import reserve, session

result = session(3, 7, [(1, "temporary")], reserve, True, ("B", "A"))
print(result["calls"], result["remaining"], result["stop"])
