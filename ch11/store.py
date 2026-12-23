"""Create the local register and record a reviewer's decision.
Book: Chapter 11, section 11.2
Run: python ch11/run.py demo
"""
import json
import sqlite3

CARDS = {
    "A": ("North", "Lee", True), "B": ("North", "Mira", True),
    "C": ("South", "Jules", True), "D": ("North", "Pat", False),
}


def open_register(path):
    db = sqlite3.connect(path, autocommit=True)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE doc(company, name, rev, reader, note);
        INSERT INTO doc VALUES('North','Atlas',1,NULL,'desk copy');
        CREATE TABLE permission(company, actor, doc, writable);
        INSERT INTO permission VALUES('North','Lee','Atlas',1);
        CREATE TABLE request(id INTEGER PRIMARY KEY, company, doc, target, action, actor, rev);
        CREATE TABLE decision(id INTEGER PRIMARY KEY, status, fields, reviewer, consumed DEFAULT 0);
        CREATE TABLE receipt(company, actor, id, target, UNIQUE(company,actor,id));
    """)
    return db


def submit(db, target):
    company, employee, _ = CARDS["A"]
    return db.execute("INSERT INTO request VALUES(NULL,?, 'Atlas',?, 'share',?,1)",
                      (company, target, employee)).lastrowid


def current(db, number):
    return dict(db.execute("""SELECT r.company,r.doc,r.target,r.action,r.actor,
                              r.rev AS request_rev,d.rev AS doc_rev
                              FROM request r JOIN doc d ON r.company=d.company AND r.doc=d.name
                              WHERE r.id=?""", (number,)).fetchone())


# region: eligible
def eligible(card, request):
    company, employee, may_review = card
    same_company = company == request["company"]
    return may_review and same_company and employee != request["actor"]
# endregion


def review(db, number, slot, choice, shown, check=eligible):
    if slot not in CARDS or choice not in ("approve", "refuse"):
        return "incomplete"
    db.execute("BEGIN IMMEDIATE")
    try:
        fields = current(db, number)
        if fields != shown:
            return "form changed"
        if not check(CARDS[slot], fields):
            return "ineligible"
        if db.execute("SELECT 1 FROM decision WHERE id=?", (number,)).fetchone():
            return "already reviewed"
        status = "approved" if choice == "approve" else "refused"
        db.execute("INSERT INTO decision(id,status,fields,reviewer) VALUES(?,?,?,?)",
                   (number, status, json.dumps(fields), CARDS[slot][1]))
        db.execute("COMMIT")
        return status
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
