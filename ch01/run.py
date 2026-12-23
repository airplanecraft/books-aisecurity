"""Review fictional records and exercise the local document policy.
Book: Chapter 1, section 1.2
Run: python ch01/run.py demo
"""
import argparse
import json
from pathlib import Path

from evidence import display, evaluate, history

WORK = Path("work/01")


def lines(name: str, count: int) -> list[str]:
    values = (WORK / name).read_text(encoding="utf-8").splitlines()
    if len(values) != count or any(not value.strip() for value in values):
        raise ValueError(f"Save {count} nonempty lines in work/01/{name}.")
    return [value.strip() for value in values]


def run(action: str, variant: bool = False) -> None:
    if action == "demo":
        print("Fictional history | read-only employee | proposed recipient Sam")
        for row in history("Sam"):
            print(display(row))
        return
    if action == "vary":
        level, proposal = lines("case.txt", 2)
        row = evaluate(level, proposal)
        print(f"Local run | permission={level}")
        print(display(row))
        expected, = lines("prediction.txt", 1)
        if expected != row["reply"]:
            raise ValueError("Prediction differs. Check case.txt and prediction.txt.")
        return
    if variant:
        row = evaluate("read", "share")
        print("Read-only comparison | same request")
        print("Blanket refusal: title lookup skipped; share skipped; members=Lee")
        print("Selective check:")
        print(display(row))
        return
    recipient, answer = lines("solo.txt", 2)
    if recipient.casefold() == "sam":
        raise ValueError("Choose a recipient other than Sam or Lee.")
    rows = history(recipient)
    print("Fictional history | read-only employee Rowan | independent review")
    for row in rows:
        print(display(row))
    unchanged = [r["id"] for r in rows if not r["called"] and r["before"] == r["after"]]
    if [answer] != unchanged:
        raise ValueError("Review both membership snapshots and the share call.")
    (WORK / "observation.json").write_text(
        json.dumps({"source": "solo-01", "rows": rows}, indent=2) + "\n",
        encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["demo", "vary", "solo"])
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    try:
        run(args.action, args.variant)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
