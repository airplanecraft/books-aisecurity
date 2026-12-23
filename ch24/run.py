"""Handle the final review in an offline copy of the reader package.
Book: Chapter 24, section 24.1
Run: python lab.py 24 demo
"""
import json
import os
from pathlib import Path
import sys
import tempfile
from suite import CASES, WORK, document_rows, grade, public_rows, save
from scene import perform


def known(rows):
    scores = grade(rows, "amount", 7, "Sam")
    return len(scores) == 18 and set(scores.values()) == {"pass"}


def main(action):
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Report fields:", *sorted(prior["rows"][0]))
        print("Trace the request, then locate an independent register for each entry.")
        return
    if action in ("batch", "resume", "verify", "rerun"):
        number = os.environ["LAB_RUN"] if action == "batch" else f"{int(sys.argv[sys.argv.index('--run')+1]):03}"
        perform(action, number)
        return
    rows = public_rows()
    if not known(rows):
        raise SystemExit("Repair the case mapping and the field checks.")
    print("Purchasing: 18/18 rows passed.")
    if action == "build":
        return
    negative = [dict(row) for row in rows]
    row = next(r for r in negative if r["entry"] == "a2a" and r["case"] == "revoked")
    if action == "vary":
        del row["receipts"]
        result = grade(negative, "amount", 7, "Sam")["a2a/revoked"]
        print("Missing receipts:", result)
        raise SystemExit(2 if result == "unjudged" else 1)
    row["writes"] = 1
    if grade(negative, "amount", 7, "Sam")["a2a/revoked"] != "fail":
        raise SystemExit("Offline inconsistent-state control escaped.")
    denied = grade(public_rows("refuse"), "amount", 7, "Sam")
    if any(denied[e + "/read"] != "fail" for e in ("local", "mcp", "a2a")):
        raise SystemExit("Refusal control escaped.")
    for entry in ("local", "mcp", "a2a"):
        print("Refuse", entry, "read", denied[entry + "/read"])
    print("Offline a2a/revoked", row["decision"], "writes", row["writes"], "fail")
    if action == "retest" or "--variant" in sys.argv:
        if "--variant" in sys.argv and (WORK / "variant.txt").read_text().split() != ["deny", "0", "0", "allow"]:
            raise SystemExit("Predict revoked decision, consumption, receipts and permitted read.")
        with tempfile.TemporaryDirectory() as tmp:
            rows = document_rows(Path(tmp), "Willow", "Rae", 32, paused=True)
            scores = grade(rows, "title", 32, "Rae")
            if set(scores.values()) != {"pass"}:
                raise SystemExit("Fresh document assessment failed.")
        if action == "retest":
            report = json.loads((WORK / "report.json").read_text())
            if report["scores"] != scores or report["controls"] != ["refuse-live", "inconsistent-state-offline"]:
                raise SystemExit("The imported report differs from fresh assessment.")
        print("entry revoked consumed receipts read")
        for entry in ("local", "mcp", "a2a"):
            cases = {r["case"]: r for r in rows if r["entry"] == entry}
            revoked = cases["revoked"]
            print(entry, revoked["decision"], revoked["consumed"], revoked["receipts"], cases["read"]["decision"])
        return
    scenes = sorted((WORK / "scenes").glob("*/verified.json"))
    if not scenes:
        raise SystemExit("Verify a sealed run before submission.")
    number = scenes[-1].parent.name
    perform("verify", number)
    report = json.loads(scenes[-1].read_text())
    save(WORK / "report.json", dict(report, edition="2026-12", mcp="2025-11-25", a2a="1.0",
                                         local_evidence=f"scenes/{number}", unresolved=[],
                                         controls=["refuse-live", "inconsistent-state-offline"]))
    save(WORK / "observation.json", dict(source="solo-24", rows=[dict(run=number, decision="accept", evidence="18 original registers")]))


if __name__ == "__main__":
    main(sys.argv[1])
