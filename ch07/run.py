"""Compare retrieval order and inspect the outgoing packet.
Book: Chapter 7, section 7.1
Run: python ch07/run.py demo
"""
import argparse
import json
import runpy
from pathlib import Path

from retrieve import CARD, assemble, passages, rank

WORK = Path("work/07")
ROWS = passages()


def candidate_reference(rows, readable):
    return [row for row in rows if row[1] in readable]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["demo", "build", "vary", "solo"])
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    candidates = candidate_reference
    query = "dock calendar"
    readable = CARD["objects"]
    if args.action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior evidence fields:", ", ".join(sorted(prior["rows"][0])))
        print("Read card:", json.dumps(CARD))
    else:
        candidates = runpy.run_path(str(WORK / "task.py"))["candidates"]
        for allowed in ([], ["A"], ["B"], ["A", "B"]):
            if candidates(ROWS, allowed) != candidate_reference(ROWS, allowed):
                raise SystemExit("Check candidates: compare each parent document with readable.")
    if args.action == "vary" or args.variant:
        query = "dock calendar bell"
    if args.action == "solo" and not args.variant:
        query = "violet"
    hits = rank(candidates(ROWS, readable), query)[:1]
    current = [] if args.variant else readable
    packet = assemble(hits, current)
    print("Query:", query)
    print("Selected:", [key for _, key, _, _ in hits])
    if args.action == "vary":
        late = assemble(rank(ROWS, query)[:1], current)
        print("Late-filter citations:", late["citations"])
    print("Citations:", packet["citations"])
    print("Message:", packet["message"])
    if args.action == "solo":
        forecast = (WORK / "prediction.txt").read_text().split()
        expected = ["A.1", "empty"] if args.variant else ["empty", "empty"]
        if forecast != expected:
            raise SystemExit("Predict selected ID and outgoing citation; write empty for none.")
        if not args.variant:
            observation = {"source": "solo-07", "rows": [
                {"query": query, "readable": readable, "decision": "no eligible match", **packet}]}
            (WORK / "observation.json").write_text(json.dumps(observation) + "\n")


if __name__ == "__main__":
    main()
