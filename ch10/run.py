"""Run the local document register and reopen a numbered scene.
Book: Chapter 10, section 10.3
Run: python lab.py 10 demo
"""
import argparse
import json
import os
import runpy
import sqlite3
from pathlib import Path
from store import apply_once, create, snapshot

work = Path("work/10")
session = ("North", "Lee")
parser = argparse.ArgumentParser()
parser.add_argument("action")
parser.add_argument("--run", type=int)
parser.add_argument("--variant", action="store_true")
args = parser.parse_args()
action = args.action
number = os.environ.get("LAB_RUN", "001")
ticket = "N-47"
doc = "Index" if action == "solo" else "Atlas"
request = dict(doc=doc, member="Mina", rev=4 if doc == "Index" else 7)
if action == "retry":
    if args.run is None:
        raise SystemExit("Supply --run with the original scene.")
    scene = work / "runs" / f"{args.run:03}"
    meta = json.loads((scene / "scene.json").read_text())
    if meta not in [dict(chapter=10, ticket=ticket, run=args.run, phase=p, path=str((scene/"register.db").resolve())) for p in ("before","cut")]:
        raise SystemExit("Wrong scene.")
    db = sqlite3.connect((scene/"register.db").resolve().as_uri()+"?mode=rw",uri=True,autocommit=True)
    stamp = db.execute("SELECT chapter,ticket,run,phase,path FROM scene").fetchone()
    if stamp != (10,ticket,args.run,meta["phase"],meta["path"]):
        raise SystemExit("Database belongs to another scene.")
else:
    path = ":memory:"
    if action in ("cut","before"):
        scene = work / "runs" / number
        scene.mkdir(parents=True, exist_ok=False)
        path = scene / "register.db"
    db = create(path)
    if action in ("cut","before"):
        meta = dict(chapter=10,ticket=ticket,run=int(number),phase=action,path=str(path.resolve()))
        db.execute("CREATE TABLE scene(chapter,ticket,run,phase,path)")
        db.execute("INSERT INTO scene VALUES(?,?,?,?,?)",tuple(meta.values()))
        (scene/"scene.json").write_text(json.dumps(meta))
        print("Scene:",number,"ticket:",ticket,"phase:",action)
if action == "demo":
    prior = json.loads((work/"observation.json").read_text())
    print("Prior:", prior["source"], "rows:",len(prior["rows"]))
    print("First row fields:",", ".join(sorted(prior["rows"][0])))
if action in ("build","vary","solo"):
    choose = runpy.run_path(str(work/"task.py"))["expected_revision"]
    for version in (4,7,12):
        if choose({"revision":version}) != version:
            raise SystemExit("Read the revision field in task.py and save.")
    request["rev"] = choose(snapshot(db,doc))
print("Opening:", snapshot(db,doc))
try:
    result = apply_once(db,session,ticket,request,before=action=="before")
    print("Reply:", "unavailable" if action=="cut" else result)
except ValueError as error:
    if action != "before":
        raise
    print("Reply: unavailable")
if action in ("vary","solo"):
    if args.variant:
        db.execute("DELETE FROM grants WHERE actor='Lee'")
    elif action == "vary":
        request = dict(request,doc="Index")
    try:
        print("Repeat:", apply_once(db,session,ticket,request))
    except ValueError as error:
        print("Repeat refused:",error)
end = snapshot(db,doc)
print("Closing:",end)
if action == "solo":
    expected = f"{end['revision']} {end['receipts']}"
    if (work/"prediction.txt").read_text().strip() != expected:
        raise SystemExit("Compare your prediction with the register.")
    if not args.variant:
        observation = dict(source="solo-10",rows=[dict(ticket=ticket,document=doc,**end)])
        (work/"observation.json").write_text(json.dumps(observation))
db.close()
