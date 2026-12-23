"""Rehearse one fixed approved change and compare fictional delivery records.
Book: Chapter 14, section 14.1
Run: python lab.py 14 bridge-cut
"""
import argparse
import os
from pathlib import Path
import sqlite3


def dispatch(db, before=False):
    db.execute("BEGIN IMMEDIATE")
    try:
        revision, permitted = db.execute("SELECT revision, permitted FROM doc").fetchone()
        if not permitted:
            raise ValueError("Permission withdrawn.")
        if db.execute("SELECT 1 FROM receipt WHERE ticket='R7'").fetchone():
            outcome = "saved"
        else:
            if revision != 7:
                raise ValueError("Review the new revision.")
            db.execute("UPDATE doc SET revision=8, member='Sam'")
            db.execute("INSERT INTO receipt VALUES ('R7',8)")
            outcome = "new"
        db.execute("ROLLBACK" if before else "COMMIT")
        return outcome
    except Exception:
        db.execute("ROLLBACK")
        raise


def cards():
    print("Fictional records, one fresh register per entrance. Reviewer: Mira. Request: Lee.")
    for entry in ("local", "child", "delegate"):
        for permitted, approved in ((False, True), (True, False), (True, True)):
            result = "deny" if not permitted else ("write" if approved else "wait")
            print(entry, "R7 received", "permission", permitted, "approved", approved, result,
                  "rev=8 members=Lee,Sam receipts=1" if result == "write" else "rev=7 members=Lee receipts=0")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("chapter", choices=["14", "17", "18"])
    parser.add_argument("action", choices=["bridge-cut", "bridge-before", "bridge-retry", "bridge-paths"])
    parser.add_argument("--run", type=int)
    args = parser.parse_args()
    if args.action == "bridge-paths":
        cards()
        return
    retry = args.action == "bridge-retry"
    if retry != (args.run is not None):
        parser.error("Only bridge-retry needs --run.")
    number = args.run if retry else int(os.environ["LAB_RUN"])
    directory = Path("work") / args.chapter / "runs" / f"{number:03}"
    path = (directory / "bridge.db").resolve()
    if not retry:
        directory.mkdir(parents=True, exist_ok=False)
    if retry and not path.is_file():
        raise SystemExit("Missing scene. Stop and check the original number.")
    db = sqlite3.connect(path.as_uri() + ("?mode=rw" if retry else "?mode=rwc"), uri=True, autocommit=True)
    try:
        if not retry:
            db.executescript("""
                CREATE TABLE binding(chapter, number, location);
                CREATE TABLE doc(revision, permitted, member);
                INSERT INTO doc VALUES(7,1,NULL);
                CREATE TABLE receipt(ticket TEXT PRIMARY KEY, revision INTEGER);
            """)
            db.execute("INSERT INTO binding VALUES(?,?,?)", (args.chapter, number, str(path)))
        if db.execute("SELECT * FROM binding").fetchall() != [(args.chapter, number, str(path))]:
            raise SystemExit("Use the original scene.")
        outcome = dispatch(db, args.action == "bridge-before")
        print(f"Scene: {number:03} R7", directory)
        if retry:
            revision = db.execute("SELECT revision FROM doc").fetchone()[0]
            count = db.execute("SELECT count(*) FROM receipt").fetchone()[0]
            print(f"{outcome} revision={revision} receipts={count}")
        else:
            print("Reply unavailable. Reopen this scene.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
