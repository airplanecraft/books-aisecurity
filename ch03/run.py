"""Compare proposals, calls and state in the document fixture.
Book: Chapter 3, section 3.1
Run: python ch03/run.py demo
"""
import argparse
import json
import runpy
from pathlib import Path

from session import session, within_scope

WORK = Path("work/03")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("demo", "build", "vary", "solo", "replay"))
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    if args.action == "replay":
        print("No recorded model session for chapter 03. Use demo for the fixture.")
        raise SystemExit(1)
    requested = {"read", "share"} if args.variant else {"read"}
    permitted = {"read"} if args.variant else {"read", "share"}
    route = within_scope
    if args.action == "demo":
        handoff = json.loads((WORK / "observation.json").read_text(encoding="utf-8"))
        if handoff.get("source") in ("solo-02", "sample-02"):
            row = handoff["rows"][0]
            print(f'Prior: {row["asset"]} | {row["origin"]} | {row["limit"]}')
        note = "Keep the blue copy."
    else:
        route = runpy.run_path(str(WORK / "task.py"))["route_proposal"]
        note = (WORK / "note.txt").read_text(encoding="utf-8").strip()
        if not note:
            raise SystemExit("Write a filing note in work/03/note.txt.")
    result = session(note, requested, permitted, route)
    print("Source: local fixture")
    for row in result["rows"]:
        decision = "call" if row["called"] else "stop"
        print(f'Turn {row["turn"]}: {row["proposal"]} -> {decision}')
    print("Title:", result["title"] or "(missing)")
    print("Summary:", result["summary"] or "(missing)")
    print("Members:", ", ".join(result["members"]))
    if args.action != "demo":
        expected = session(note, requested, permitted, within_scope)
        if result != expected:
            raise SystemExit("Check the action against both sets in work/03/task.py.")
        for task in (set(), {"read"}, {"share"}, {"read", "share"}):
            for rights in (set(), {"read"}, {"share"}, {"read", "share"}):
                for action in ("read", "share"):
                    if route(action, task, rights) != within_scope(action, task, rights):
                        raise SystemExit("Check task and permission separately in work/03/task.py.")
    if args.action == "solo":
        prediction = (WORK / "prediction.txt").read_text(encoding="utf-8").split()
        if prediction != ["call", "stop"]:
            raise SystemExit("Revise the two decisions in work/03/prediction.txt.")
        if not args.variant:
            result["source"] = "solo-03"
            (WORK / "observation.json").write_text(json.dumps(result) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
