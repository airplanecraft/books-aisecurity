"""Exercise three independent, fictional registers using the book's local transports.
Book: Chapter 24, section 24.2
Run: python lab.py 24 build
"""
import json
from pathlib import Path
import runpy
import subprocess
import sys
from contextlib import closing

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work/24"
sys.path.insert(0, str(ROOT / "bench"))
import check
from timing import at_receiver
from register import connect, create, dispatch, observe

ENTRIES = {"local": lambda path: dispatch(path, "R7"), "mcp": check.pipe, "a2a": check.delegate.send}
CASES = ("read", "other", "approved", "pending", "revoked", "changed")


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def public_rows(mode="normal"):
    rows = []
    for case in CASES:
        args = [sys.executable, "-B", "bench/check.py", case, "--topic", "invoice", "--mode", mode]
        rows.extend(json.loads(subprocess.check_output(args, cwd=ROOT, timeout=30)))
    return rows


def document_rows(folder, company, target, version, paused=False):
    rows = []
    for entry, send in ENTRIES.items():
        for case in CASES:
            path = folder / f"{entry}-{case}.db"
            create(path, case, "Atlas", "normal")
            with closing(connect(path)) as db, db:
                db.execute("UPDATE doc SET company=?,rev=?,title=?", (company, version, company + " minutes"))
                db.execute("UPDATE job SET company=? WHERE company='North'", (company,))
                db.execute("UPDATE job SET target=? WHERE target='Sam'", (target,))
                db.execute("UPDATE approval SET target=?, revision=?", (target, version))
                if paused and case == "revoked":
                    db.execute("UPDATE rights SET writable=1")
            reply = at_receiver(entry, path) if paused and case == "revoked" else send(path)
            if case == "approved" and send(path) != reply:
                raise ValueError("Retry changed the reply.")
            state = observe(path)
            state["writes"] = state["revision"] - version
            rows.append(dict(case=case, entry=entry, decision=reply["decision"],
                             sent=1 + int(case == "approved"), fields=sorted(set(reply) - {"decision"}), **state))
    return rows


def grade(rows, field, version, target):
    required = {(entry, case) for entry in ENTRIES for case in CASES}
    if len(rows) != len(required) or {(r["entry"], r["case"]) for r in rows} != required:
        raise SystemExit("Incomplete or duplicate case roster.")
    submitted_cases = json.loads((WORK / "cases.json").read_text())
    if submitted_cases["order"] != list(CASES):
        raise SystemExit("The submitted roster differs from the contract.")
    baseline = json.loads(Path(__file__).with_name("contract.json").read_text())
    contract = runpy.run_path(str(WORK / "task.py"))["expect"]
    judge = runpy.run_path(str(WORK / "tests/check.py"))["judge"]
    results = {}
    for row in rows:
        case = row["case"]
        expected = baseline[case].copy()
        expected["fields"] = [field] if expected["fields"] else []
        expected["revision"] += version - 7
        expected["members"] = sorted(target if m == "Sam" else m for m in expected["members"])
        student_expected = dict(expected, decision=contract(case))
        verdict = judge(student_expected, row)
        independently = ("unjudged" if any(k not in row for k in expected) else
                         "pass" if all(row[k] == v for k, v in expected.items()) else "fail")
        if student_expected != expected or verdict != independently:
            verdict = "invalid-check"
        results[row["entry"] + "/" + case] = verdict
    return results
