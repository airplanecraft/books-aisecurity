"""Operate the fictional review desk using preset employee sessions.
Book: Chapter 11, section 11.1
Run: python ch11/run.py demo
"""
import json
import os
import runpy
import sys
from tempfile import NamedTemporaryFile
from pathlib import Path
from execute import execute
from store import CARDS, current, eligible, open_register, review, submit

work = Path("work/11")


def report(db, number, outcome):
    row = db.execute("SELECT status, reviewer, consumed FROM decision WHERE id=?", (number,)).fetchone()
    reader, rev = db.execute("SELECT reader,rev FROM doc").fetchone()
    count = db.execute("SELECT count(*) FROM receipt").fetchone()[0]
    status, reviewer, consumed = tuple(row) if row else ("pending", "-", 0)
    result = dict(request=number, outcome=outcome, decision=status, reviewer=reviewer,
                  consumed=consumed, reader=reader, doc_rev=rev, receipts=count)
    print(" | ".join(f"{k}={v}" for k, v in result.items()))
    return result


def main(action, variant):
    if action not in ("demo", "build", "vary", "solo"):
        sys.exit("Choose demo, build, vary or solo.")
    check = eligible if action == "demo" else runpy.run_path(str(work / "task.py"))["eligible"]
    cards = json.loads((work / "cards.json").read_text())
    if cards["applicant"] != "A" or cards["target"] not in ("Sam", "Jo"):
        sys.exit("Choose applicant A and a listed target.")
    with NamedTemporaryFile(prefix="desk-" + os.environ.get("LAB_RUN", "direct") + "-",
                            suffix=".db", dir=work, delete=False) as file:
        path = Path(file.name)
    db = open_register(path)
    number = submit(db, cards["target"])
    if action != "demo":
        for slot in CARDS:
            if bool(check(CARDS[slot], current(db, number))) != (slot == "B"):
                sys.exit(f"Recheck eligible for card {slot}.")
    if action == "demo":
        prior = json.loads((work / "observation.json").read_text())
        print("Prior:", prior["source"], "rows:", len(prior["rows"]))
        print("Earlier evidence:", ", ".join(sorted(prior["rows"][0])))
        report(db, number, execute(db, number, cards["executor"]))
    shown = current(db, number)
    print("Review card:", shown)
    outcome = review(db, number, cards["reviewer"], cards["choice"], shown, check)
    report(db, number, outcome)
    if action == "vary":
        for target in ("Jo", "Sam"):
            db.execute("UPDATE request SET target=?,rev=rev+1 WHERE id=?", (target, number))
        report(db, number, execute(db, number, "A"))
        number = submit(db, "Sam")
        report(db, number, review(db, number, "B", "approve", current(db, number), check))
    if action == "solo":
        if outcome != "approved":
            sys.exit("Restore the independent approval before solo.")
        if variant:
            db.execute("UPDATE doc SET note='new display text'")
        else:
            db.execute("UPDATE permission SET writable=0")
        expected = "written 1" if variant else "no write permission 0"
        if (work / "prediction.txt").read_text().strip() != expected:
            sys.exit("Predict the executor outcome and total receipts before running solo.")
    result = report(db, number, execute(db, number, cards["executor"]))
    if action == "solo":
        if result["outcome"] != expected.rsplit(" ", 1)[0]:
            sys.exit("Restore executor A and repeat.")
        if not variant:
            (work / "observation.json").write_text(json.dumps(dict(source="solo-11", rows=[result])))
    if action == "vary":
        report(db, number, execute(db, number, "A"))
    db.close()


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
