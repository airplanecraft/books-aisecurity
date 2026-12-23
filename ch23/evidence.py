"""Generate two interleaved request timelines and independently inspect committed state.
Book: Chapter 23, section 23.1
Run: python lab.py 23 demo
"""
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from scene import create, write


def evidence(gap=False):
    with TemporaryDirectory() as tmp:
        path = create(Path(tmp)/"case")
        events = []
        with sqlite3.connect(path) as db:
            for job, attempt in [("R7","A1"),("R8","A2")]:
                events.append(dict(job=job,attempt=attempt,tool="revise",stage="received"))
            for actor,job,attempt in [("Ren","R8","A2"),("Lee","R7","A1")]:
                stage = write(db,actor,job,attempt)
                events.append(dict(job=job,attempt=attempt,tool="revise",stage=stage))
        with sqlite3.connect(path.as_uri()+"?mode=ro",uri=True) as reader:
            receipts = reader.execute("SELECT job,attempt,revision FROM success").fetchall()
            revision = reader.execute("SELECT revision FROM asset").fetchone()[0]
            reasons = reader.execute("SELECT job,reason FROM diagnostic").fetchall()
        return dict(events=[e for e in events if not gap or e["job"]!="R8"],
                    receipts=receipts,revision=revision,reasons=[] if gap else reasons)


# region: view
def project(role, event):
    fields = {"operator": ("job","stage"),
              "reviewer": ("job","attempt","tool","stage")}
    return {key: event[key] for key in fields.get(role, ())}
# endregion
