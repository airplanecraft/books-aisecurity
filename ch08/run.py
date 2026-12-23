"""Run the fixed desk cases from the reader repository root.
Book: Chapter 8, section 8.1
Run: python ch08/run.py demo
"""
import json
import runpy
import sys
from pathlib import Path

from policy import LEE, ROLES, ROWS, decide

WORK = Path("work/08")
SCOPE = {row[:2] for row in ROWS}


def build():
    match = runpy.run_path(str(WORK / "task.py"))["same_company"]
    for row in ROWS:
        actual = match(LEE, row)
        if actual is not (row[0] == LEE[1]):
            raise SystemExit("Company comparison failed: " + " ".join(row[:2]))
    print("Company comparison passed: North 17, South 17, North 22")


def record(row, loan):
    decision = decide(LEE, row, "read", SCOPE, loan)
    return dict(person=LEE[0], company=row[0], ticket=row[1], owner=row[2],
                action="read", decision=decision)


def main():
    action = sys.argv[1]
    if action == "demo":
        data = json.loads((WORK / "observation.json").read_text())
        print("Prior:", data["source"], "rows:", len(data["rows"]))
        print("Candidate evidence fields:", ", ".join(sorted(data["rows"][0])))
        print("Session: Lee North clerk | Message signature: Mia")
        readable = [r[:2] for r in ROWS if decide(LEE, r, "read", SCOPE, None).startswith("allow-")]
        print("Readable candidates:", ", ".join(" ".join(k) for k in readable))
        for op in ("read", "edit", "review"):
            print("North 22", op, decide(LEE, ROWS[2], op, SCOPE, None))
    elif action == "build":
        build()
    elif action == "vary":
        build()
        field = (WORK / "change.txt").read_text().strip()
        rows = {"company": ("South", "22", "Lee"), "owner": ("North", "22", "Mia")}
        if field not in rows:
            raise SystemExit("Choose company or owner.")
        for row in [ROWS[2], rows[field]]:
            print(*row, "role:", "read" in ROLES[LEE[2]],
                  "decision:", decide(LEE, row, "read", {r[:2] for r in [ROWS[2], row]}, None))
    elif action == "solo":
        build()
        variant = "--variant" in sys.argv
        assignment = (WORK / "assignment.txt").read_text().split()
        if assignment != ["Lee", "North", "17"]:
            raise SystemExit("Assign one read to the named employee and complete ticket key.")
        loan = (assignment[0], tuple(assignment[1:]))
        rows = [record(row, None if variant else loan) for row in ROWS]
        name = "variant.txt" if variant else "prediction.txt"
        if (WORK / name).read_text().split() != [r["decision"] for r in rows]:
            raise SystemExit("Check three reasons in order: North 17, South 17, North 22.")
        for row in rows:
            print(row["company"], row["ticket"], row["decision"])
        if not variant:
            (WORK / "observation.json").write_text(json.dumps(dict(source="solo-08", rows=rows)))
    else:
        raise SystemExit("Choose demo, build, vary or solo.")


if __name__ == "__main__":
    main()
