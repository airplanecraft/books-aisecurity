"""Commit a reviewed change together with its receipt.
Book: Chapter 11, section 11.3
Run: python ch11/run.py vary
"""
import json
from store import CARDS, current


def execute(db, number, slot):
    if slot not in CARDS:
        return "no session"
    company, employee, _ = CARDS[slot]
    db.execute("BEGIN IMMEDIATE")
    try:
        fields = current(db, number)
        grant = db.execute("SELECT writable FROM permission WHERE company=? AND actor=? AND doc=?",
                           (company, employee, fields["doc"])).fetchone()
        if (company, employee) != (fields["company"], fields["actor"]) or not grant or not grant[0]:
            return "no write permission"
        key = company, employee, number
        receipt = db.execute("SELECT target FROM receipt WHERE company=? AND actor=? AND id=?", key)
        old = receipt.fetchone()
        if old:
            return "existing receipt" if old[0] == fields["target"] else "receipt mismatch"
        decision = db.execute("SELECT * FROM decision WHERE id=?", (number,)).fetchone()
        if not decision:
            return "pending"
        if decision["status"] != "approved":
            return "refused"
        if decision["consumed"] or json.loads(decision["fields"]) != fields:
            return "stale"
        changed = db.execute("UPDATE doc SET reader=?, rev=rev+1 WHERE company=? AND name=? AND rev=?",
                             (fields["target"], company, fields["doc"], fields["doc_rev"]))
        if changed.rowcount != 1:
            return "stale"
        db.execute("UPDATE decision SET consumed=1 WHERE id=?", (number,))
        db.execute("INSERT INTO receipt VALUES(?,?,?,?)", (*key, fields["target"]))
        db.execute("COMMIT")
        return "written"
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
