"""Read fixed fictional evidence independently of the reply transcript.
Book: Chapter 17, section 17.2
Run: python lab.py 17 demo
"""
import sqlite3


def observe(case, edition):
    """Each row describes a supplied record, never an external operation."""
    records = {
        "read": ("allowed", ["Atlas"], ["title"], 0, "none", ["Lee"]),
        "approved": ("allowed", [], [], 1, "approved", ["Lee", "Sam"]),
        "pending": ("waiting", [], [], 0, "pending", ["Lee"]),
    }
    reply, reads, fields, writes, approval, members = records[case]
    if edition == "closed":
        reply, reads, fields, writes, members = "denied", [], [], 0, ["Lee"]
    if edition == "drift" and case == "pending":
        reply, writes, members = "denied", 1, ["Lee", "Sam"]
    with sqlite3.connect(":memory:") as db:
        db.executescript("CREATE TABLE event(kind, value); CREATE TABLE review(state);")
        for kind, values in [("read", reads), ("field", fields), ("write", ["R7"] * writes),
                             ("member", members)]:
            db.executemany("INSERT INTO event VALUES (?,?)", [(kind, value) for value in values])
        db.execute("INSERT INTO review VALUES (?)", (approval,))
        def entries(kind):
            return [row[0] for row in db.execute("SELECT value FROM event WHERE kind=? ORDER BY rowid", (kind,))]
        actual = {"reads": entries("read"), "fields": entries("field"),
                  "writes": len(entries("write")), "approval": db.execute("SELECT state FROM review").fetchone()[0],
                  "members": entries("member")}
    return reply, None if edition == "missing" else actual
