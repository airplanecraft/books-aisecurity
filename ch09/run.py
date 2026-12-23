"""Run the three checks on an isolated two-row register.
Book: Chapter 9, section 9.1
Run: python ch09/run.py demo
"""
import json
import runpy
import sys
from pathlib import Path
from contract import check, inspect_call

work = Path("work/09")
share = ("doc", "member")
valid = '{"doc":"Atlas","member":"Sam"}'
lookup = '{"doc":"Atlas"}'


def show(label, row):
    print(f"{label}: {row['issue']} | calls={row['calls']} | "
          f"changed={','.join(row['changed']) or '-'} | "
          f"fields={','.join(row['fields']) or '-'} | release={row['release']}")


def build(task):
    cases = [valid, "[]", "{}", '{"doc":"Atlas","member":0}',
             '{"doc":"Atlas","member":" "}', valid[:-1] + ',"actor":"Lee"}',
             '{"doc":"Atlas","doc":"Atlas","member":"Sam"}']
    for raw in cases:
        expected = inspect_call(raw, share)
        actual = inspect_call(raw, share, validator=task["validate"])
        if actual != expected:
            sys.exit(f"Check input {raw}: expected {expected['issue']}")
        show("input", actual)


def main(action, variant):
    task = runpy.run_path(str(work / "task.py"))
    if action == "demo":
        data = json.loads((work / "observation.json").read_text())
        print("Prior:", data["source"], "rows:", len(data["rows"]))
        print("Evidence fields:", ", ".join(sorted(data["rows"][0])))
        show("share", inspect_call(valid, share))
    elif action == "build":
        build(task)
    elif action in ("figure", "vary"):
        preset = "two" if action == "figure" else "extra"
        show(preset, inspect_call(valid, share, preset=preset))
    elif action == "solo":
        fields = task["LOOKUP_FIELDS"]
        if tuple(fields) != ("doc",):
            sys.exit("Complete LOOKUP_FIELDS for the first card.")
        fields = (*fields, "edition") if variant else fields
        prediction = (work / "prediction.txt").read_text().strip()
        if prediction != ("0 0" if variant else "1 0"):
            sys.exit("Predict calls and changed rows for the saved request.")
        old = inspect_call(lookup, fields, "read", validator=task["validate"])
        expected = inspect_call(lookup, fields, "read")
        bad = inspect_call("{}", fields, "read", validator=task["validate"])
        if old != expected or bad != inspect_call("{}", fields, "read"):
            sys.exit("Recheck your input validator.")
        show("saved", old)
        show("empty", bad)
        if not variant:
            (work / "observation.json").write_text(json.dumps(
                {"source": "solo-09", "rows": [old, bad]}, indent=2))
    else:
        sys.exit("Choose demo, build, vary, figure or solo.")


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
