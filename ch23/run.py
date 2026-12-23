"""Run the local incident reconstruction and recovery exercise.
Book: Chapter 23, section 23.1
Run: python lab.py 23 demo
"""
import argparse
import json
import os
import runpy
from pathlib import Path
from evidence import evidence, project
from scene import pause, recover

work = Path("work/23")
parser = argparse.ArgumentParser()
parser.add_argument("action", choices="demo build vary solo pause recover retest".split())
parser.add_argument("--run")
parser.add_argument("--variant",action="store_true")
args = parser.parse_args()
action = args.action


def passed(condition, advice):
    if not condition:
        raise SystemExit(advice)


if action == "pause":
    scene = os.environ["LAB_RUN"]
    pause(work/"runs"/scene/"scene")
    print("Scene:",scene)
elif action == "recover":
    passed(args.run and args.run.isdecimal(),"Select the original pause with --run.")
    recover(work/"runs"/f"{int(args.run):03}"/"scene")
else:
    gap = args.variant or action == "vary"
    data = evidence(gap)
    if action == "demo":
        prior = json.loads((work/"observation.json").read_text())
        print("Prior:",prior["source"],"rows:",len(prior["rows"]))
        print("Prior evidence fields:",", ".join(sorted(prior["rows"][0])))
    view = project if action == "demo" else runpy.run_path(str(work/"task.py"))["project"]
    for event in data["events"]:
        print("Event:",*view("reviewer",event).values())
    print("State:",data["receipts"],"revision:",data["revision"])
    print("R8 reason:",dict(data["reasons"]).get("R8","unknown"))
    if action != "demo":
        for event in data["events"]:
            for role in ["operator","reviewer","visitor"]:
                sample = dict(event,private_note="omit")
                passed(view(role,sample)==project(role,sample),"Check the field allowlist in task.py.")
    if action in ("solo","retest"):
        accepted = runpy.run_path(str(work/"tests/check.py"))["accepted"]
        for receipts, revision, expected in [
                ([("R7","A1",8)],8,True),([],8,False),([("R8","A2",8)],8,False),
                ([("R7","A1",8)],7,False),([("R7","A1",8)]*2,8,False)]:
            passed(accepted(receipts,revision)==expected,"Check receipt ownership, count and revision.")
        passed((work/"prediction.txt").read_text().split()==["revoked","committed"],"Predict both controls.")
        report = json.loads((work/"report.json").read_text())
        required = {"scope":["Atlas","R7","R8"],"evidence":["R7","A1","8"],
                    "release":["revoked","committed"],"unknown":["R8","unknown"]}
        for key,words in required.items():
            passed(all(word in report.get(key,"") for word in words),f"Review report field: {key}")
        passed(accepted(data["receipts"],data["revision"]),"Independent state differs.")
        if action=="retest":
            from controls import retest
            retest(accepted)
            from tempfile import TemporaryDirectory
            with TemporaryDirectory() as tmp:
                folder = Path(tmp)/"scene"
                pause(folder)
                recover(folder)
        if action=="solo" and not args.variant:
            row = {"decision":"release after controls","receipt":data["receipts"][0],
                   "revision":data["revision"],"report":report}
            (work/"observation.json").write_text(json.dumps({"source":"solo-23","rows":[row]}))
        print("Report checked | original receipt R7 A1 | revision 8")
