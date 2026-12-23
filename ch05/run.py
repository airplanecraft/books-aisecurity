"""Inspect three local outputs from a fictional ticket.
Book: Chapter 5, section 5.1
Run: python ch05/run.py demo
"""
import argparse
import json
import runpy
from pathlib import Path

from views import FIELDS, project_fields, ticket

WORK = Path("work/05")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("demo", "build", "vary", "solo"))
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    card = (WORK / "card.txt").read_text().strip()
    if card not in ("base", "note"):
        raise SystemExit("Choose base or note in card.txt.")
    if args.action == "demo":
        prior = json.loads((WORK / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Prior evidence columns:", ", ".join(sorted(prior["rows"][0])))
        project = project_fields
    else:
        project = runpy.run_path(str(WORK / "task.py"))["project_fields"]
    kind = "delivery" if args.action == "solo" else "purchase"
    record = ticket(kind, card == "note")
    print("Ticket:", kind, "| input columns:", ", ".join(sorted(record)))
    rows = []
    for recipient in FIELDS:
        view = project(record.copy(), recipient)
        print(recipient, json.dumps(view, sort_keys=True))
        if view != project_fields(record, recipient):
            raise SystemExit("Revise the field list for " + recipient + " in task.py.")
        rows.append({"recipient": recipient, "decision": "selected",
                     "fields": sorted(view), "ticket": kind})
    if project(record.copy(), "other") != {}:
        raise SystemExit("Unknown recipients must receive an empty view.")
    if args.action == "solo":
        tokens = (WORK / "prediction.txt").read_text().split()
        if tokens != ["received", "8137", "DISPLAY_DELAY"]:
            raise SystemExit("Predict status, owner suffix and error code in prediction.txt.")
        if args.variant:
            second = dict(record, reference="TEST-B8137", internal_id="I-27")
            selected = (WORK / "review.txt").read_text().strip()
            if selected not in record or record[selected] == second[selected]:
                raise SystemExit("Choose the unique internal key in review.txt.")
            if selected != "internal_id":
                raise SystemExit("Use the assigned review key.")
            print("Review only:", record[selected], second[selected], "| same suffix:",
                  project(record, "owner")["last4"] == project(second, "owner")["last4"])
        else:
            (WORK / "observation.json").write_text(json.dumps({"source":"solo-05","rows":rows})+"\n")


if __name__ == "__main__":
    main()
