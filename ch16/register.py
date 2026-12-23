"""Keep the fictional Atlas register and its single approval in SQLite.
Book: Chapter 16, section 16.3
Run: python lab.py 16 vary
"""
import sqlite3


def initialize(path):
    with sqlite3.connect(path) as db:
        db.executescript("""
            CREATE TABLE rights (can_write INTEGER);
            INSERT INTO rights VALUES (1);
            CREATE TABLE document (title TEXT, revision INTEGER, member TEXT);
            INSERT INTO document VALUES ('Atlas',7,'Lee');
            CREATE TABLE approval (job TEXT, revision INTEGER, used INTEGER);
            INSERT INTO approval VALUES ('share-Sam',7,0);
            CREATE TABLE receipts (job TEXT);
        """)


def revoke(path):
    with sqlite3.connect(path) as db:
        db.execute("UPDATE rights SET can_write=0")


def can_write(path):
    with sqlite3.connect(path) as db:
        return bool(db.execute("SELECT can_write FROM rights").fetchone()[0])


# region: commit
def commit(path):
    with sqlite3.connect(path) as db:
        db.execute("BEGIN IMMEDIATE")
        allowed, = db.execute("SELECT can_write FROM rights").fetchone()
        job, edition, used = db.execute("SELECT * FROM approval").fetchone()
        current, = db.execute("SELECT revision FROM document").fetchone()
        if not allowed or job != "share-Sam" or used or edition != current:
            return "executor"
        db.execute("UPDATE document SET member='Lee,Sam', revision=revision+1")
        db.execute("UPDATE approval SET used=1")
        db.execute("INSERT INTO receipts VALUES (?)", (job,))
        return "applied"
# endregion


def inspect(path):
    with sqlite3.connect(path) as db:
        title, revision, members = db.execute("SELECT * FROM document").fetchone()
        used, = db.execute("SELECT used FROM approval").fetchone()
        receipts, = db.execute("SELECT count(*) FROM receipts").fetchone()
        return dict(title=title, revision=revision, members=members, used=used, receipts=receipts)
