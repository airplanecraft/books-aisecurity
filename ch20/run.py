"""Review fixed fictional records and check a local maintenance rule.
Book: Chapter 20, section 20.1
Run: python lab.py 20 demo
"""
import json
from pathlib import Path
import runpy
import sys

from cases import retest, verdict

WORK = Path("work/20")
# Each card covers one isolated operation, one counter and no other writer.
CARDS = {
    "C4": (0, 7, 8),
    "M2": (0, 7, None),
    "M2-supplement": (0, 7, 7),
    "P9": (0, 12, 13),
    "Q6": (0, 21, None),
}


def review(card):
    expected, before, after = CARDS[card]
    decision = verdict(expected, before, after)
    print(card, "expected_delta", expected, "before", before, "after", after, decision)
    return decision


def main(action, variant):
    if action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Previous evidence fields:", ", ".join(sorted(prior["rows"][0])))
        review("C4")
        return
    if action == "vary":
        review("M2")
        review("M2-supplement")
    rule = runpy.run_path(str(WORK / "task.py"))["allow_write"]
    for permitted in (False, True):
        status, after = retest(permitted, rule)
        print("permit", permitted, "before", 7, "after", after, status)
        if status != "match":
            sys.exit("Restore the normal control in work/20/task.py and retry.")
    if action == "solo":
        card = "Q6" if variant else "P9"
        status = review(card)
        priority = "collect" if status == "open" else "repair"
        if (WORK / "prediction.txt").read_text().split() != [status, priority]:
            sys.exit("Predict status and next action for the assigned card.")
        if not variant:
            expected, before, after = CARDS[card]
            row = dict(card=card, disposition=status, next_action=priority,
                       expected_delta=expected, before=before, after=after, group="development")
            (WORK / "observation.json").write_text(json.dumps(dict(source="solo-20", rows=[row])))


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
