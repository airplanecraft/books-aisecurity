"""Operate the offline release exercise.
Book: Chapter 21, section 21.1
Run: python lab.py 21 demo
"""
import json
import os
import runpy
import sys

from records import WORK, MODES, observations, evaluate, decision
from scene import scene, save


def suite():
    reports = {}
    for mode in MODES:
        cases = evaluate(observations(mode))
        reports[mode] = decision(cases)
        print(mode, reports[mode], "passed", list(cases.values()).count("pass"), "/", len(cases))
    if list(reports.values()) != ["ship", "hold", "hold"]:
        raise SystemExit("Repair release() in work/21/task.py.")
    return reports


def main(action):
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior case fields:", *sorted(prior["rows"][0]))
        row = observations("drift")["a2a/revoked"]
        print("revoked:", row)
        missing = runpy.run_path(str(WORK / "tests/check.py"))["missing"]
        compare = runpy.run_path(str(WORK / "policy.py"))["compare"]
        expected = json.loads((WORK / "cases.json").read_text())["revoked"]
        print("Given gate:", "unjudged" if missing(row) else compare(expected, row))
        return
    if action == "batch":
        scene(action, os.environ["LAB_RUN"])
        return
    if action in ("resume", "verify", "rerun"):
        if "--run" not in sys.argv:
            raise SystemExit("Supply --run with the original batch number.")
        scene(action, f"{int(sys.argv[sys.argv.index('--run') + 1]):03}")
        return
    if action == "vary":
        rows = observations("normal")
        rows["a2a/approved"][2] = None
        results = evaluate(rows)
        print("a2a/approved", results["a2a/approved"], decision(results))
        raise SystemExit(2 if results["a2a/approved"] == "unjudged" else 1)
    reports = suite()
    if action == "solo":
        if "--variant" in sys.argv:
            if (WORK / "variant.txt").read_text().strip() != "new baseline":
                raise SystemExit("Predict whether a changed contract needs a new baseline.")
            print("Contract changed: new baseline")
            return
        if (WORK / "prediction.txt").read_text().split() != list(reports.values()):
            raise SystemExit("Compare all three forecasts.")
        verified = sorted((WORK / "scenes").glob("*/verified.json"))
        if not verified:
            raise SystemExit("Reopen and verify the sealed batch first.")
        number = verified[-1].parent.name
        scene("verify", number)
        save(WORK / "report.json", {"batch": number, "edition": "2026-12", "record_schema": 1,
                                    "decisions": reports})
        save(WORK / "observation.json", {"source": "solo-21", "rows": [
            {"batch": number, **reports, "evidence": "18 fixed cards per implementation"}]})
    if action == "retest":
        report = json.loads((WORK / "report.json").read_text())
        if reports != report["decisions"]:
            raise SystemExit("Fresh results differ from submitted report.")
        print("Rebuilt three practice batches from local fixtures.")


if __name__ == "__main__":
    main(sys.argv[1])
