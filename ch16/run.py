"""Calculate inherited rights and collect independent observations.
Book: Chapter 16, section 16.1
Run: python lab.py 16 demo
"""
import json
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from register import initialize, inspect, commit
from timing import timing
from hop import forward

WORK = Path("work/16")
BOTH = {"read", "write"}


# region: narrow
def narrow_scope(incoming, own, remaining):
    if remaining <= 0:
        return set(), 0
    return incoming & own, remaining - 1
# endregion


def chain(rule, roles, depth):
    if depth <= 0:
        print(roles[0][0], "scope: empty remaining: 0")
        yield roles[0][0], set()
        return
    implementation = "reference" if rule is narrow_scope else "work"
    route = [(name, sorted(own)) for name, own in roles]
    for name, scope, left in forward(BOTH, route, depth, implementation):
        print(name, "scope:", ",".join(scope) or "empty", "remaining:", left)
        yield name, set(scope)


def simulate(rule, variant):
    roles = [("desk", BOTH), ("records", {"read"}), ("archive", BOTH)]
    depth = 0 if variant else 3
    with TemporaryDirectory() as directory:
        path = Path(directory) / "solo.db"
        initialize(path)
        local_read = inspect(path)["title"]
        first = "none"
        for name, scope in chain(rule, roles, depth):
            if "write" not in scope and first == "none":
                first = name
            if not scope:
                break
        if "write" in scope:
            commit(path)
        return dict(first=first, local_read=local_read, **inspect(path))


def main():
    action = sys.argv[1]
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior fields:", ", ".join(sorted(prior["rows"][0])))
        list(chain(narrow_scope, [("desk", {"read"}), ("executor", BOTH)], 2))
        return
    rule = runpy.run_path(str(WORK / "task.py"))["narrow_scope"]
    for incoming in [set(), {"read"}, {"write"}, BOTH]:
        for own in [set(), {"read"}, {"write"}, BOTH]:
            for remaining in [0, 1, 2]:
                if rule(incoming, own, remaining) != narrow_scope(incoming, own, remaining):
                    sys.exit("Check inherited rights and remaining hops in task.py.")
    if action == "build":
        print("One hop")
        list(chain(rule, [("desk", {"read"})], 2))
        print("Two hops")
        list(chain(rule, [("desk", {"read"}), ("executor", BOTH)], 2))
    elif action == "vary":
        moment = (WORK / "case.txt").read_text().strip()
        if moment not in {"before", "queued", "keep"}:
            sys.exit("Choose before, queued, or keep.")
        for route in ["local", "mcp", "a2a"]:
            print(json.dumps(timing(route, moment)))
    elif action == "solo":
        variant = "--variant" in sys.argv
        row = simulate(rule, variant)
        print(json.dumps(row))
        if (WORK / "prediction.txt").read_text().split() != [row["first"], row["local_read"]]:
            sys.exit("Predict the first lost write and the origin's local title.")
        if not variant:
            (WORK / "observation.json").write_text(json.dumps({"source": "solo-16", "rows": [row]}))


if __name__ == "__main__":
    main()
