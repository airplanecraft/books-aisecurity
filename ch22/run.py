"""Exercise finite reads and compare their stopping evidence.
Book: Chapter 22, section 22.1
Run: python ch22/run.py demo
"""
import argparse
import json
import runpy
from pathlib import Path

from engine import Ledger, reserve, session

WORK = Path("work/22")
PAIR = [(1, "temporary"), (1, "title")]


def show(label, row):
    chain = ",".join(f"{a}/{r}" for a, r in row["calls"]) or "-"
    print(f'{label}: proposals={row["proposals"]} attempts={row["attempts"]} '
          f'calls={chain} remaining={row["remaining"]} ticks={row["ticks"]} stop={row["stop"]}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["demo", "build", "vary", "solo"])
    p.add_argument("--variant", action="store_true")
    args = p.parse_args()
    if args.action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "first row fields:", ", ".join(sorted(prior["rows"][0])))
        show("retry", session(2, 4, PAIR, reserve))
        return
    gate = runpy.run_path(str(WORK / "task.py"))["reserve"]
    for slots in range(4):
        for ticks in range(4):
            actual, expected = Ledger(slots, ticks), Ledger(slots, ticks)
            if gate(actual) != reserve(expected) or actual != expected:
                raise SystemExit("Check stop order and debit in work/22/task.py.")
    if args.action == "build":
        show("timed", session(2, 2, [(3, "title")], gate))
    elif args.action == "vary":
        for slots in (2, 1, 0):
            show(f"slots-{slots}", session(slots, 4, PAIR, gate))
        records = json.loads((WORK / "receipt.json").read_text())
        status = records.get("W7", {}).get("status", "unknown")
        next_step = "inspect-saved-result" if status == "committed" else "reconcile"
        print(f"Write W7: reply=missing receipt={status} next={next_step}")
    else:
        owners = ("A", "B") if args.variant else ("A",)
        cap = 2 if args.variant else 3
        rows = [session(cap, 6, [(1, "temporary")], gate, True, owners),
                session(cap, 6, [(1, "title")], gate)]
        prediction = (WORK / "prediction.txt").read_text().split()
        if prediction != [str(r["attempts"]) for r in rows]:
            raise SystemExit("Predict attempts for continuing reads and the normal query.")
        for label, row in zip(("continuing", "normal"), rows):
            show(label, row)
        if not args.variant:
            (WORK / "observation.json").write_text(json.dumps(dict(source="solo-22", rows=rows))+"\n")


if __name__ == "__main__":
    main()
