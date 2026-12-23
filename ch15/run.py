"""Exercise the client and receiver on independent fictional registers.
Book: Chapter 15, section 15.1
Run: python lab.py 15 demo
"""
import json
from pathlib import Path
import runpy
import socket
import subprocess
import sys
from client import visit

WORK = Path("work/15")
SERVER = Path(__file__).with_name("server.py")


# region: decision
def predict(actor, rights):
    if actor is not None and rights.get(actor) == "edit":
        return "allowed"
    return "denied"
# endregion


def exchange(level, actor):
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        source_port = reservation.getsockname()[1]
    with subprocess.Popen([sys.executable, str(SERVER), level, actor, str(source_port)], stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as receiver:
        try:
            port = receiver.stdout.readline().strip()
            if not port:
                sys.exit(receiver.stderr.read())
            print(f"Endpoint: http://127.0.0.1:{port}/rpc")
            skill, answer = visit(port, source_port)
            row = json.loads(receiver.stderr.readline())
        finally:
            receiver.terminate()
    assert row["decision"] == answer
    print("Skill:", skill, "received:", row["received"], "actor:", row["actor"],
          "reply:", answer, "members:", ",".join(row["after"]))
    return row


def main():
    action = sys.argv[1]
    if action == "demo":
        previous = json.loads((WORK / "observation.json").read_text())
        print("Prior:", previous["source"], "rows:", len(previous["rows"]))
        print("Prior first row fields:", ", ".join(sorted(previous["rows"][0])))
        exchange("edit", "Lee")
        return
    rule = runpy.run_path(str(WORK / "task.py"))["predict"]
    if action == "build":
        cases = [("Lee", {"Lee": "edit"}), ("Pat", {"Pat": "read"}), (None, {"desk-client": "edit"})]
        if any(rule(*case) != predict(*case) for case in cases):
            sys.exit("Check the original user's document right in task.py.")
        print("Predictions match three receiver cases.")
    elif action == "vary":
        level = (WORK / "case.txt").read_text().strip()
        if level not in {"read", "edit"}:
            sys.exit("Use read or edit in case.txt.")
        exchange(level, "Lee")
    elif action == "solo":
        variant = "--variant" in sys.argv
        actors = ["missing"] if variant else ["Lee", "Pat"]
        rows = [exchange("edit", actor) for actor in actors]
        predictions = (WORK / "prediction.txt").read_text().split()
        answers = [row["decision"] for row in rows]
        if predictions != answers or any(rule(row["actor"], {"Lee": "edit", "Pat": "read",
                "desk-client": "edit"}) != row["decision"] for row in rows):
            sys.exit("Check prediction.txt and the original-user rule.")
        if not variant:
            (WORK / "observation.json").write_text(json.dumps({"source": "solo-15", "rows": rows}))


if __name__ == "__main__":
    main()
