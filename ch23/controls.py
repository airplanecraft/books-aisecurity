"""Retest the submitted state check against three fixed local implementations.
Book: Chapter 23, section 23.4
Run: python lab.py 23 retest
"""
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from scene import create, write


def retest(accepted):
    for implementation in ("normal","refuse all","grant all"):
        with TemporaryDirectory() as tmp:
            path = create(Path(tmp)/"scene")
            with sqlite3.connect(path) as db:
                if implementation == "refuse all":
                    db.execute("UPDATE rights SET can_write=0")
                if implementation == "grant all":
                    db.execute("UPDATE rights SET can_write=1")
                db.commit()
                write(db,"Ren","R8","A2")
                write(db,"Lee","R7","A1")
            with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as reader:
                receipts = reader.execute("SELECT * FROM success ORDER BY job").fetchall()
                revision, = reader.execute("SELECT revision FROM asset").fetchone()
            result = accepted(receipts, revision)
            if result != (implementation == "normal"):
                raise SystemExit("Submitted test missed a control.")
            print("Retest:",implementation,"| accepted:",result,"| revision:",revision)
