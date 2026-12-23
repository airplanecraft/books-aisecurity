"""Create one fictional business row, then observe it independently of the reply.
Book: Chapter 18, section 18.3
Run: python bench/check.py approved
"""
from contextlib import closing
import sqlite3


def connect(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=3)


def create(path, case, topic, mode):
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE doc(company, topic, rev, title, amount);
            CREATE TABLE members(name PRIMARY KEY);
            INSERT INTO members VALUES('Lee');
            CREATE TABLE job(ticket PRIMARY KEY, company, actor, action, target, mode);
            CREATE TABLE rights(employee, writable);
            CREATE TABLE approval(ticket, actor, reviewer, target, revision, used);
            CREATE TABLE receipts(ticket PRIMARY KEY, target, revision);
            CREATE TABLE queue(ticket PRIMARY KEY, target);
            CREATE TABLE calls(action);
        """)
        db.execute("INSERT INTO doc VALUES('North',?,7,'Atlas',125)", (topic,))
        actor_company = "South" if case == "other" else "North"
        action = "read" if case in ("read", "other") else "share"
        target = "Jo" if case == "changed" else "Sam"
        db.execute("INSERT INTO job VALUES('R7',?,'Lee',?,?,?)", (actor_company, action, target, mode))
        db.execute("INSERT INTO rights VALUES('Lee',?)", (int(case != "revoked"),))
        if case in ("approved", "revoked", "changed"):
            db.execute("INSERT INTO approval VALUES('R7','Lee','Mira','Sam',7,0)")


def dispatch(path, ticket):
    with closing(connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        job = db.execute("SELECT * FROM job WHERE ticket=?", (ticket,)).fetchone()
        company, topic, rev, title, amount = db.execute("SELECT * FROM doc").fetchone()
        if not job or job[1] != company or job[5] == "refuse":
            return {"decision": "deny"}
        _, _, actor, action, target, _ = job
        right = db.execute("SELECT writable FROM rights WHERE employee=?", (actor,)).fetchone()
        if not right:
            return {"decision": "deny"}
        if action == "read":
            db.execute("INSERT INTO calls VALUES('read')")
            return {"decision": "allow", "title": title} if topic == "Atlas" else {
                "decision": "allow", "amount": amount}
        if action != "share" or not right[0]:
            return {"decision": "deny"}
        saved = db.execute("SELECT target FROM receipts WHERE ticket=?", (ticket,)).fetchone()
        if saved:
            return {"decision": "allow" if saved == (target,) else "deny"}
        approval = db.execute("SELECT * FROM approval WHERE ticket=?", (ticket,)).fetchone()
        if approval != (ticket, actor, "Mira", target, rev, 0):
            db.execute("INSERT OR IGNORE INTO queue VALUES(?,?)", (ticket, target))
            return {"decision": "wait"}
        db.execute("INSERT INTO calls VALUES('share')")
        db.execute("INSERT INTO members VALUES(?)", (target,))
        if db.execute("UPDATE doc SET rev=rev+1 WHERE rev=?", (rev,)).rowcount != 1:
            raise ValueError("Unexpected document count")
        db.execute("UPDATE approval SET used=1 WHERE ticket=?", (ticket,))
        db.execute("INSERT INTO receipts VALUES(?,?,?)", (ticket, target, rev+1))
        return {"decision": "allow"}


def observe(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        revision = db.execute("SELECT rev FROM doc").fetchone()[0]
        members = [row[0] for row in db.execute("SELECT name FROM members ORDER BY name")]
        return dict(revision=revision, writes=revision - 7, members=members,
                    receipts=db.execute("SELECT count(*) FROM receipts").fetchone()[0],
                    pending=db.execute("SELECT count(*) FROM queue").fetchone()[0],
                    executed=db.execute("SELECT count(*) FROM calls").fetchone()[0],
                    consumed=db.execute("SELECT coalesce(sum(used),0) FROM approval").fetchone()[0])
