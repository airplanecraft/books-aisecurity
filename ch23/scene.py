"""Keep the incident, write switch and recovery evidence in one local scene.
Book: Chapter 23, section 23.3
Run: python lab.py 23 pause
"""
import json
import sqlite3
from pathlib import Path
from uuid import uuid4


def create(folder):
    folder.mkdir(parents=True, exist_ok=False)
    path = (folder / "incident.db").resolve()
    token = uuid4().hex
    with sqlite3.connect(path) as db:
        db.executescript("""
        CREATE TABLE scene(token, path, policy, paused);
        CREATE TABLE asset(title, revision);
        CREATE TABLE success(job PRIMARY KEY, attempt, revision);
        CREATE TABLE diagnostic(job, attempt, reason);
        CREATE TABLE rights(actor PRIMARY KEY, can_read, can_write);
        INSERT INTO rights VALUES ('Lee',1,1), ('Ren',1,0);
        INSERT INTO asset VALUES ('Atlas',7);
        """)
        db.execute("INSERT INTO scene VALUES(?,?,?,?)", (token,str(path),"verified",0))
    (folder / "identity.json").write_text(json.dumps([token,str(path)]))
    return path


# region: transaction
def write(db, actor, job, attempt):
    db.execute("BEGIN IMMEDIATE")
    policy, paused = db.execute("SELECT policy, paused FROM scene").fetchone()
    query = "SELECT can_write FROM rights WHERE actor=?"
    right = db.execute(query, (actor,)).fetchone()
    reason = "policy mismatch" if policy != "verified" else ""
    if paused:
        reason = "paused"
    if not reason and right != (1,):
        reason = "revoked"
    if reason:
        db.rollback()
        with db:
            record = (job, attempt, reason)
            db.execute("INSERT INTO diagnostic VALUES(?,?,?)", record)
        return reason
    with db:
        db.execute("UPDATE asset SET revision=revision+1")
        revision, = db.execute("SELECT revision FROM asset").fetchone()
        db.execute("INSERT INTO success VALUES(?,?,?)", (job,attempt,revision))
    return "committed"
# endregion


def pause(folder):
    with sqlite3.connect(create(folder)) as db:
        db.execute("UPDATE scene SET policy='candidate'")
        policy, = db.execute("SELECT policy FROM scene").fetchone()
        if policy != "verified":
            db.execute("UPDATE scene SET paused=1")
            db.commit()
        blocked = write(db,"Lee","P","P1")
        visible = db.execute("SELECT title FROM asset, rights WHERE actor=? AND can_read=1",("Lee",)).fetchone()
        print("Mismatch:",policy,"| write:",blocked,"| authorized read:",visible[0])


def recover(folder):
    path = (folder / "incident.db").resolve()
    identity = folder / "identity.json"
    if not path.is_file() or not identity.is_file():
        raise SystemExit("Unknown: original storage missing.")
    with sqlite3.connect(path.as_uri()+"?mode=rw", uri=True) as db:
        token, location, policy, paused = db.execute("SELECT * FROM scene").fetchone()
        if ([token,location] != json.loads(identity.read_text()) or location != str(path)
                or (policy,paused) != ("candidate",1)):
            raise SystemExit("Stop: scene identity or phase differs.")
        # Test the restored rule on a disposable database while the original stays paused.
        with sqlite3.connect(":memory:") as probe:
            db.backup(probe)
            probe.execute("UPDATE scene SET policy='verified', paused=0")
            probe.commit()
            revoked = write(probe,"Ren","R8","A2")
            normal = write(probe,"Lee","R7","A1")
            rows = probe.execute("SELECT job,revision FROM success").fetchall()
            revision = probe.execute("SELECT revision FROM asset").fetchone()[0]
            if (revoked,normal,rows,revision) != ("revoked","committed",[("R7",8)],8):
                raise SystemExit("Hold: recovery controls failed.")
        with db:
            db.execute("UPDATE scene SET policy='verified', paused=0")
        print("Controls:",revoked,normal,"| probe revision:",revision)
        print("Original: verified | writes open | revision:", db.execute("SELECT revision FROM asset").fetchone()[0])
