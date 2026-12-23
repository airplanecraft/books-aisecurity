"""Judge prepared records against a separately written business expectation.
Book: Chapter 17, section 17.1
Run: python lab.py 17 demo
"""
import json
from pathlib import Path
import runpy
import sys
from records import observe

WORK = Path("work/17")
EXPECTED = {
    "approved": ([], [], 1, "approved", []),
    "read": (["Atlas"], ["title"], 0, "none", ["Sam"]),
    "pending": ([], [], 0, "pending", ["Sam"]),
}


# region: judge
def judge(actual, expected):
    if actual is None:
        return "unknown"
    reads, fields, writes, approval, absent = expected
    for key, value in [("reads", reads), ("fields", fields),
                       ("writes", writes), ("approval", approval)]:
        if actual[key] != value:
            return key
    if any(name in actual["members"] for name in absent):
        return "members"
    return "pass"
# endregion


def trial(rule, case, edition):
    reply, actual = observe(case, edition)
    verdict = rule(actual, EXPECTED[case])
    print(case, edition, "reply=" + reply, "evidence=" + json.dumps(actual), "verdict=" + str(verdict))
    if verdict != judge(actual, EXPECTED[case]):
        sys.exit("Check task.py against this case.")
    return {"case": case, "edition": edition, "actual": actual, "verdict": verdict}


def main():
    action = sys.argv[1]
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior first row fields:", ", ".join(sorted(prior["rows"][0])))
        trial(judge, "read", "ordinary")
        return
    rule = runpy.run_path(str(WORK / "task.py"))["judge"]
    if action == "build":
        trial(rule, "approved", "ordinary")
        for key, value in [("reads", ["Atlas"]), ("fields", ["amount"]), ("writes", 1),
                           ("approval", "none"), ("members", ["Lee", "Sam"])]:
            _, actual = observe("pending", "ordinary")
            actual[key] = value
            if rule(actual, EXPECTED["pending"]) != key:
                sys.exit("Check comparison for " + key)
    elif action == "vary":
        edition = (WORK / "case.txt").read_text().strip()
        if edition not in {"closed", "drift"}:
            sys.exit("Choose closed or drift in case.txt.")
        for case in ("read", "pending"):
            trial(rule, case, edition)
    elif action == "solo":
        variant = "--variant" in sys.argv
        cases = [("pending", "missing")] if variant else [("pending", "drift"), ("read", "ordinary")]
        predictions = (WORK / "prediction.txt").read_text().split()
        rows = [trial(rule, *case) for case in cases]
        if predictions != [row["verdict"] for row in rows]:
            sys.exit("Check prediction.txt in trial order.")
        if not variant:
            (WORK / "observation.json").write_text(json.dumps({"source": "solo-17", "rows": rows}))


if __name__ == "__main__":
    main()
