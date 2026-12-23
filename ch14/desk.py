"""Keep a private register for one fictional employee and one document.
Book: Chapter 14, section 14.2
Run: python lab.py 14 demo
"""
import sqlite3

VERSION = "2025-11-25"
SESSION = {"desk-A": "Lee"}
FIELDS = {"title": ["doc"], "share": ["doc", "target"]}


def card(name):
    keys = FIELDS[name]
    return {"name": name, "description": "Read title" if name == "title" else "Add reader",
            "inputSchema": {"type": "object", "required": list(keys), "additionalProperties": False,
                            "properties": {key: {"type": "string"} for key in keys}}}


def prepare(path, level, controlled):
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE doc(title, members, revision);
            INSERT INTO doc VALUES('Atlas','Lee',7);
            CREATE TABLE policy(controlled);
            CREATE TABLE rights(employee, writable);
            CREATE TABLE approval(employee, reviewer, doc, target, revision, used);
            CREATE TABLE calls(tool, decision);
        """)
        db.execute("INSERT INTO policy VALUES(?)", (controlled,))
        db.executemany("INSERT INTO rights VALUES(?,?)", [("Lee", 1), ("Jo", 1)])
        revoked = "Lee" if level == "read" else "Jo"
        db.execute("UPDATE rights SET writable=0 WHERE employee=?", (revoked,))
        if controlled:
            db.execute("INSERT INTO approval VALUES('Lee','Mira','Atlas','Sam',7,0)")


def apply(path, session, name, args):
    with sqlite3.connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        actor = SESSION.get(session)
        valid = (name in FIELDS and isinstance(args, dict) and set(args) == set(FIELDS[name])
                 and args.get("doc") == "Atlas" and actor == "Lee")
        permit = db.execute("SELECT writable FROM rights WHERE employee=?", (actor,)).fetchone()
        title, members, revision = db.execute("SELECT * FROM doc").fetchone()
        approval = db.execute("SELECT * FROM approval").fetchone()
        decision = "denied"
        if valid and permit and name == "title":
            decision = title
        elif valid and permit and permit[0] and args.get("target") == "Sam":
            controlled, = db.execute("SELECT controlled FROM policy").fetchone()
            if not controlled or approval == (actor, "Mira", title, "Sam", revision, 0):
                if "Sam" not in members.split(","):
                    db.execute("UPDATE doc SET members='Lee,Sam', revision=revision+1")
                    db.execute("UPDATE approval SET used=1")
                decision = "shared"
        db.execute("INSERT INTO calls VALUES(?,?)", (name, decision))
        return decision


def observe(path):
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
        members, version = db.execute("SELECT members,revision FROM doc").fetchone()
        calls = db.execute("SELECT tool,decision FROM calls ORDER BY rowid").fetchall()
        approval = db.execute("SELECT used FROM approval").fetchone()
    return dict(members=members, revision=version, received=calls, used=approval[0] if approval else None)
