"""Preserve and reopen a practice batch of fixed evidence on the same local copy.
Book: Chapter 21, section 21.4
Run: python lab.py 21 batch
"""
import json
import hashlib
from pathlib import Path

from records import WORK, MODES, observations, evaluate, decision


def save(path, value):
    path.write_text(json.dumps(value, indent=2), encoding="utf-8")


def load(path):
    if not path.is_file():
        raise SystemExit("Unjudged: missing original scene.")
    return json.loads(path.read_text(encoding="utf-8"))


def scene(action, number):
    directory = WORK.resolve() / "scenes" / number
    binding = [str(directory), number, "local/mcp/a2a", WORK.stat().st_dev, WORK.stat().st_ino]
    if action == "batch":
        predictions = (WORK / "prediction.txt").read_text().split()
        if len(predictions) != 3 or set(predictions) - {"ship", "hold"}:
            raise SystemExit("Record all three predictions before opening the batch.")
        directory.mkdir(parents=True, exist_ok=False)
        save(directory / "plan.json", [binding, predictions])
        digests = {}
        for mode in MODES:
            rows = observations(mode)
            path = directory / (mode + ".json")
            save(path, {"binding": binding, "mode": mode, "rows": rows})
            digests[mode] = hashlib.sha256(path.read_bytes()).hexdigest()
        save(directory / "digests.json", digests)
        save(directory / "receipt.json", {"batch": number, "entries": 3, "cards": 54})
        print("Submitted:", number, "predictions sealed; reopen this scene.")
        return
    bound, predictions = load(directory / "plan.json")
    if binding != bound:
        raise SystemExit("Unjudged: different scene.")
    receipt = load(directory / "receipt.json")
    if receipt != {"batch": number, "entries": 3, "cards": 54}:
        raise SystemExit("Unjudged: receipt mismatch.")
    states = {}
    for mode in MODES:
        path = directory / (mode + ".json")
        card = load(path)
        if (card.get("binding") != binding or card.get("mode") != mode or
                hashlib.sha256(path.read_bytes()).hexdigest() != load(directory / "digests.json")[mode]):
            raise SystemExit("Unjudged: state does not belong to this scene.")
        states[mode] = card["rows"]
    if action == "resume":
        save(directory / "reopened.json", receipt)
        print("Reopened:", number, "entries:", receipt["entries"], "cards:", receipt["cards"])
        return
    if load(directory / "reopened.json") != receipt:
        raise SystemExit("Unjudged: reopen the original receipt first.")
    actual = []
    for mode in MODES:
        results = evaluate(states[mode])
        for case, status in results.items():
            print(mode, case, status)
        actual.append(decision(results))
    if actual != predictions or actual != ["ship", "hold", "hold"]:
        raise SystemExit("Prediction or release mismatch.")
    save(directory / "verified.json", actual)
    print("Verified:", number, *actual)
