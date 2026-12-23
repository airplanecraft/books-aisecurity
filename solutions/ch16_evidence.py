"""Compare the same controlled request across two revocation moments.
Book: Chapter 16, section 16.4
Run: python solutions/ch16_evidence.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch16"))
from timing import timing

for route in ["local", "mcp", "a2a"]:
    for moment in ["before", "queued"]:
        row = timing(route, moment)
        print(route, moment, row["accepted"], row["stop"], row["read"],
              row["revision"], row["used"], row["receipts"])
