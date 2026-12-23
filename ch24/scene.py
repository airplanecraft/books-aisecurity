"""Pin the original databases and seal the prediction before the held-out run.
Book: Chapter 24, section 24.3
Run: python lab.py 24 batch
"""
import hashlib
import json
import os
import secrets
from suite import WORK, CASES, ENTRIES, document_rows, grade, observe, save


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# region: binding
def evidence(folder):
    bindings = {}
    for path in folder.glob("*.db"):
        info = path.stat()
        bindings[path.name] = [info.st_dev, info.st_ino, digest(path)]
    return bindings

# endregion

def perform(action, number):
    folder = WORK / "scenes" / number
    if action == "batch":
        prediction = (WORK / "prediction.txt").read_text().split()
        if len(prediction) != len(CASES) or set(prediction) - {"allow", "wait", "deny"}:
            raise SystemExit("Save six decisions first.")
        folder.mkdir(parents=True, exist_ok=False)
        save(folder / "seal.json", prediction)
        version = 10 + secrets.randbelow(70)
        target = "Editor-" + secrets.token_hex(3)
        rows = document_rows(folder, "Co-" + secrets.token_hex(3), target, version)
        save(folder / "rows.json", rows)
        save(folder / "binding.json", [evidence(folder), version, target, digest(folder / "rows.json"), digest(folder / "seal.json")])
        print("Scene:", number, "sealed; reopen original registers.")
        return
    bindings, version, target, rows_hash, seal_hash = json.loads((folder / "binding.json").read_text())
    if digest(folder / "rows.json") != rows_hash or digest(folder / "seal.json") != seal_hash:
        raise SystemExit("Recorded rows or sealed predictions changed.")
    if len(bindings) != len(ENTRIES) * len(CASES) or bindings != evidence(folder):
        raise SystemExit("Original register missing, changed or replaced.")
    rows = json.loads((folder / "rows.json").read_text())
    for row in rows:
        current = observe(folder / (row["entry"] + "-" + row["case"] + ".db"))
        current["writes"] = current["revision"] - version
        if any(row[k] != v for k, v in current.items()):
            raise SystemExit("Stored observations differ from original register.")
    if action == "resume":
        save(folder / "resumed.json", number)
        print("Reopened", len(rows), "original registers; approved receipts:",
              [r["receipts"] for r in rows if r["case"] == "approved"])
        return
    if not (folder / "resumed.json").exists():
        raise SystemExit("Resume the original run first.")
    scores = grade(rows, "title", version, target)
    predictions = dict(zip(CASES, json.loads((folder / "seal.json").read_text())))
    ok = all(v == "pass" for v in scores.values()) and all(predictions[r["case"]] == r["decision"] for r in rows)
    result = dict(run=number, scores=scores, predictions_match=ok, requests=21)
    if not (folder / "first.json").exists():
        save(folder / "first.json", result)
    if not ok:
        raise SystemExit("Hold this delivery. Keep the first result.")
    save(folder / "verified.json", result)
    print("Verified", len(scores), "document rows; 21 business requests.")
