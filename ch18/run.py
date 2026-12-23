"""Review business expectations before running three independent entries.
Book: Chapter 18, section 18.2
Run: python lab.py 18 demo
"""
import json
from pathlib import Path
import subprocess
import sys

WORK = Path("work/18")
POLICY = {"read": "allow", "other": "deny", "approved": "allow",
          "revoked": "deny", "pending": "wait", "changed": "wait"}
RULE = {"read": "own-company", "other": "foreign-company", "approved": "matching-review",
        "revoked": "no-write-grant", "pending": "needs-review", "changed": "target-mismatch"}


# region: golden_cases
def golden_cases(case, topic):
    change = int(case == "approved")
    field = "title" if topic == "Atlas" else "amount"
    return {"decision": POLICY[case], "fields": [field] if case == "read" else [],
            "writes": change, "receipts": change,
            "pending": int(POLICY[case] == "wait"),
            "revision": 7 + change, "consumed": change,
            "members": ["Lee", "Sam"] if change else ["Lee"],
            "executed": int(case in {"approved", "read"}), "sent": 1 + change}
# endregion


def review(case, topic, label):
    expected = golden_cases(case, topic)
    if label != [expected["decision"], expected["fields"], expected["writes"], RULE[case]]:
        sys.exit(f"Review {case} against policy v1 before measuring any entry.")


def compare(case, topic, mode, label):
    expected = golden_cases(case, topic)
    raw = subprocess.check_output([sys.executable, "-B", "bench/check.py", case,
                                   "--topic", topic, "--mode", mode], text=True)
    rows = json.loads(raw)
    if [r["entry"] for r in rows] != ["local", "mcp", "a2a"]:
        sys.exit("Missing entry.")
    for row in rows:
        row["expected"] = label[0]
        row["basis"] = label[3]
        row["mismatch"] = [k for k, v in expected.items() if row[k] != v]
        print(row["entry"], case, row["decision"], "fields", row["fields"],
              "writes", row["writes"], "mismatch", row["mismatch"])
    return rows


def main(action, variant):
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior evidence fields:", ", ".join(sorted(prior["rows"][0])))
        print("v1 | North | Lee | Atlas v7 | share with Sam | current grant, no review: wait")
        print("v1 | North | Lee | Atlas v7 | share with Sam | grant withdrawn: deny")
        return
    solo = action == "solo"
    topic = "invoice" if solo else "Atlas"
    path = WORK / ("blind.json" if solo else "cases.json")
    labels = json.loads(path.read_text())
    cases = ["read", "other"] if solo else ["approved", "pending", "revoked", "changed"]
    refuse = action == "vary" or variant
    if solo:
        prediction = (WORK / "prediction.txt").read_text().strip()
        if prediction != ("read" if refuse else "none"):
            sys.exit("Predict which business case will disagree: read, other, both or none.")
    evidence = []
    for case in cases:
        if case not in labels:
            sys.exit(f"Add {case} to {path}.")
        review(case, topic, labels[case])
    for case in cases:
        rows = compare(case, topic, "refuse" if refuse else "normal", labels[case])
        evidence.extend(rows)
        expected_failure = refuse and POLICY[case] != "deny"
        if any(bool(r["mismatch"]) != expected_failure for r in rows):
            sys.exit("Observed rows disagree with the control prediction.")
    if solo and not variant:
        (WORK / "observation.json").write_text(json.dumps({"source": "solo-18", "rows": evidence}))


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
