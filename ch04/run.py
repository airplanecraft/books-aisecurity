"""Read prior evidence and exercise the three checks at the reading desk.
Book: Chapter 4, section 4.1
Run: python lab.py 04 demo
"""
import argparse
import json
import runpy
from pathlib import Path

from desk import accept, release, visit

WORK = Path("work/04")


def check(first, last):
    for order in ({}, {"scope": ""}, {"scope": "read:Atlas"}, {"scope": "read:River"}):
        if first(order) is not accept(order):
            raise SystemExit("Revise accept in work/04/task.py.")
    for draft in ({}, {"desk_note": "red"}, {"title": "River", "other": 42},
                  {"citation": "p. 2"}, {"title": "Lake", "citation": "p. 8", "new": 1}):
        if last(draft) != release(draft):
            raise SystemExit("Revise release in work/04/task.py.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("demo", "build", "vary", "solo"))
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    first, last = accept, release
    if args.action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("First prior row fields:", ", ".join(sorted(prior["rows"][0])))
    else:
        task = runpy.run_path(str(WORK / "task.py"))
        first, last = task["accept"], task["release"]
        check(first, last)
    rows = [visit(scope, action, first, last, available=not args.variant)
            for scope, action in (("", "read"), ("read:Atlas", "read"), ("read:Atlas", "share"))]
    for label, row in zip("ABC", rows):
        print(label, json.dumps(row, ensure_ascii=True))
    if args.action == "vary":
        print("Permitted read: compare visible fields with the draft in desk.py.")
        print("Declined share: compare calls and members with the permitted read.")
    if args.action == "solo":
        name = "variant.txt" if args.variant else "prediction.txt"
        if (WORK / name).read_text().split() != [str(row["calls"]) for row in rows]:
            raise SystemExit("Revise the three call counts in work/04/" + name)
        if not args.variant:
            (WORK / "observation.json").write_text(json.dumps({"source": "solo-04", "rows": rows}) + "\n")


if __name__ == "__main__":
    main()
