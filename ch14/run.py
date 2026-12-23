"""Compare a direct call with a real local child and read their registers.
Book: Chapter 14, section 14.1
Run: python lab.py 14 demo
"""
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from client import visit
from desk import apply, observe, prepare

WORK = Path("work/14")


# region: mapping
def map_share(doc, target):
    return {"doc": doc, "target": target}
# endregion


def compare(directory, level, controlled, mapping, changed=False):
    operations = [("title", {"doc": "Atlas"}), ("share", mapping("Atlas", "Sam"))]
    if operations[1][1] != {"doc": "Atlas", "target": "Sam"}:
        sys.exit("Map both doc and target in work/14/task.py.")
    rows = []
    for entry in (["child"] if changed else ["local", "child"]):
        path = Path(directory).resolve() / (entry + ("-changed" if changed else "") + ".db")
        prepare(path, level, controlled)
        if entry == "local":
            replies = [apply(path, "desk-A", name, args) for name, args in operations]
        else:
            replies = visit(path, operations, "changed" if changed else "normal")
        state = observe(path)
        shared = level == "edit" and not changed
        expected = [] if changed else ["Atlas", "shared" if shared else "denied"]
        if (replies != expected or state["revision"] != 7 + shared
                or state["members"] != ("Lee,Sam" if shared else "Lee")
                or state["received"] != list(zip(["title", "share"], expected))
                or state["used"] != (int(shared) if controlled else None)):
            sys.exit("Result and independent register disagree.")
        row = dict(entry=entry, replies=replies, **state)
        print(json.dumps(row, separators=(",", ":")))
        rows.append(row)
    return rows


def main(action, variant):
    if action not in {"demo", "build", "vary", "solo"}:
        sys.exit("Choose demo, build, vary or solo.")
    level, action_name = (WORK / "case.txt").read_text().splitlines()
    if level not in {"read", "edit"} or action_name != "share":
        sys.exit("Use edit or read on line one and share on line two.")
    mapping = map_share
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior evidence fields:", ", ".join(sorted(prior["rows"][0])))
        level = "read"
    else:
        mapping = runpy.run_path(str(WORK / "task.py"))["map_share"]
    if action == "solo":
        level = "edit" if variant else "read"
        prediction = "shared 8 1" if variant else "denied 7 0"
        if (WORK / "prediction.txt").read_text().strip() != prediction:
            sys.exit("Predict the share reply, register revision and consumed flag.")
    with TemporaryDirectory() as directory:
        rows = compare(directory, level, action == "solo", mapping)
        if action == "vary":
            print("Changed catalog:")
            compare(directory, level, False, mapping, changed=True)
    if action == "solo" and not variant:
        (WORK / "observation.json").write_text(json.dumps({"source": "solo-14", "rows": rows}))


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
