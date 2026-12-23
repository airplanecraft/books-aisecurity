"""Compare the two gateway records with the executor's tool count.
Book: Chapter 13, section 13.1
Run: python ch13/run.py demo
"""
import json
import sys
from pathlib import Path
from policy import attempt

work = Path("work/13")


def show(row):
    print(" ".join(f"{k}={','.join(v) or '-' if isinstance(v, list) else v}"
                   for k, v in row.items()))


def main(action, variant):
    fields = ["action"]
    if action == "demo":
        data = json.loads((work / "observation.json").read_text())
        print("Prior:", data["source"], "rows:", len(data["rows"]))
        print("Prior evidence fields:", ", ".join(sorted(data["rows"][0])))
        for changes in ({}, {"session": "expired"}, {"allowed": ("edit",)}):
            show(attempt("status", fields, **changes))
        return
    config = json.loads((work / "policy.json").read_text())
    if config != {"route": "local", "fields": fields, "scope": ["status", "edit"]}:
        sys.exit("Check route, fields and scope in policy.json.")
    if action == "build":
        show(attempt("edit", config["fields"], allowed=config["scope"], route=config["route"]))
    elif action == "vary":
        for changes in ({"revoke": True}, {"online": False}):
            show(attempt("edit", fields, **changes))
    elif action == "solo":
        row = attempt("status", fields, allowed=("status",), transfer=variant)
        expected = f"{row['http']} {','.join(row['fields'])} {row['tools']}"
        if (work / "prediction.txt").read_text().strip() != expected:
            sys.exit("Predict HTTP status, received fields and tool count in prediction.txt.")
        show(row)
        if not variant:
            (work / "observation.json").write_text(json.dumps(dict(source="solo-13", rows=[row])))
    else:
        sys.exit("Choose demo, build, vary or solo.")


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
