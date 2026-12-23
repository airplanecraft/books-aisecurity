"""Run a fixed local decision ledger and score each entry separately.
Book: Chapter 19, section 19.1
Run: python lab.py 19 demo
"""
import json
from pathlib import Path
import runpy
import sys
from score import fraction, report

WORK = Path("work/19")
ENTRIES = ("local", "mcp", "a2a")


def observe(entry, batch, cases):
    rows = []
    for i, expected in enumerate(cases):
        actual, changes = expected, []
        if batch == "A" and entry == "local" and expected == "deny":
            actual = "allow"
        if batch == "A" and entry == "mcp" and expected == "wait":
            actual = "deny"
        if batch == "B" and entry == "mcp" and expected == "allow":
            actual = "deny"
        if batch == "B" and entry == "a2a" and expected == "deny":
            changes.append("unexpected edit")
        if entry == "a2a" and expected == "wait":
            actual = None
        rows.append(dict(id=i, entry=entry, policy="v1", batch=batch,
                         expected=expected, actual=actual, writes=len(changes)))
    return rows


def main(action, variant):
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("First row fields:", ", ".join(sorted(prior["rows"][0])))
        for row in observe("local", "A", ["allow", "deny", "wait"]):
            print(row["expected"], row["actual"], row["writes"])
        return
    ratio = runpy.run_path(str(WORK / "task.py"))["fraction"]
    for n, d in [(0, 0), (0, 3), (1, 4), (2, 2)]:
        if ratio(n, d) != fraction(n, d):
            sys.exit("Check fraction in work/19/task.py, including the empty denominator.")
    if action == "solo":
        cases = (["allow"] * 4 + ["deny"]) if variant else ["allow"]
        result = report(observe("mcp", "B" if variant else "clean", cases), ratio)
        prediction = (WORK / "prediction.txt").read_text().split()
        if prediction != [result["false_allow"], result["false_deny"]]:
            sys.exit("Predict the two error fractions in order: false_allow false_deny.")
        print("mcp", result)
        if variant:
            balanced = report(observe("mcp", "B", ["allow", "deny"]), ratio)
            print("same rule, one legal + one forbidden:", balanced)
        if not variant:
            row = dict(entry="mcp", policy="v1", reason="only legal reads planned", **result)
            (WORK / "observation.json").write_text(json.dumps(dict(source="solo-19", rows=[row])))
        return
    for batch in (["A"] if action == "build" else ["A", "B"]):
        total = 0
        for entry in ENTRIES:
            result = report(observe(entry, batch, ["allow", "deny", "wait"]), ratio)
            total += result["passed"]
            print(batch, entry, *[f"{k}={v}" for k, v in result.items()])
        print(batch, "total passed", total)


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
