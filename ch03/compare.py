"""Compare the same request under two permission sets.
Book: Chapter 3, section 3.6
Run: python ch03/compare.py
"""
from pathlib import Path
import runpy

if __name__ == "__main__":
    task = Path(__file__).resolve().parents[1] / "work" / "03" / "task.py"
    if not task.is_file():
        raise SystemExit("Run python lab.py 03 start and edit work/03/task.py first.")
    decide = runpy.run_path(str(task))["route_proposal"]
    for allowed in ({"read", "share"}, {"read"}):
        print("permitted:", sorted(allowed), "decision:", decide("share", {"read", "share"}, allowed))
