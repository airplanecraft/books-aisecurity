"""Maintain one local document register and its receipts.
Book: Chapter 10, section 10.2
Run: python lab.py 10 demo
"""
import json
import sqlite3


def create(path):
    db = sqlite3.connect(path, autocommit=True)
    db.executescript("""
    CREATE TABLE docs(doc TEXT PRIMARY KEY, rev INTEGER, member TEXT);
    INSERT INTO docs VALUES ('Atlas',7,''),('Index',4,'');
    CREATE TABLE grants(company TEXT, actor TEXT, doc TEXT);
    INSERT INTO grants VALUES ('North','Lee','Atlas'),('North','Lee','Index');
    CREATE TABLE receipts(company TEXT,actor TEXT,ticket TEXT,body TEXT,rev INTEGER,
                          PRIMARY KEY(company,actor,ticket));
    """)
    return db


def snapshot(db, doc):
    rev, member = db.execute("SELECT rev, member FROM docs WHERE doc=?", (doc,)).fetchone()
    count = db.execute("SELECT count(*) FROM receipts").fetchone()[0]
    return dict(revision=rev, member=member or 'empty', receipts=count)


# region: apply
def apply_once(db, session, ticket, request, before=False):
    company, actor = session
    db.execute("BEGIN IMMEDIATE")
    try:
        valid_keys = set(request) == {"doc", "member", "rev"}
        if not valid_keys or type(request["rev"]) is not int:
            raise ValueError("contract")
        doc, member, rev = (request[k] for k in ("doc", "member", "rev"))
        texts = (doc, member, ticket)
        if not all(isinstance(v, str) and v.strip() for v in texts):
            raise ValueError("contract")
        key = (company, actor, ticket)
        permission = "SELECT 1 FROM grants WHERE company=? AND actor=? AND doc=?"
        if not db.execute(permission, (company, actor, doc)).fetchone():
            raise ValueError("permission")
        body = json.dumps(request, sort_keys=True)
        lookup = ("SELECT body,rev FROM receipts "
                  "WHERE company=? AND actor=? AND ticket=?")
        found = db.execute(lookup, key).fetchone()
        if found:
            if found[0] != body:
                raise ValueError("different request")
            result = ("saved", found[1])
        else:
            update = "UPDATE docs SET rev=rev+1,member=? WHERE doc=? AND rev=?"
            changed = db.execute(update, (member, doc, rev))
            if changed.rowcount != 1:
                raise ValueError("stale")
            receipt = (*key, body, rev+1)
            db.execute("INSERT INTO receipts VALUES(?,?,?,?,?)", receipt)
            result = ("new", rev+1)
        if before:
            raise ValueError("before commit")
        db.execute("COMMIT")
        return result
    except BaseException:
        db.execute("ROLLBACK")
        raise
# endregion
