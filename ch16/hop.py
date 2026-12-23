"""Receive one local handoff and forward only the remaining scope.
Book: Chapter 16, section 16.2
Run: python lab.py 16 build
"""
import json
from pathlib import Path
import runpy
import subprocess
import sys


def forward(incoming, roles, depth, implementation):
    packet = dict(incoming=sorted(incoming), roles=roles, depth=depth, implementation=implementation)
    result = subprocess.run([sys.executable, str(Path(__file__).resolve())],
                            input=json.dumps(packet), text=True, capture_output=True, timeout=10)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return json.loads(result.stdout)


def receive(packet):
    if packet["implementation"] == "reference":
        from run import narrow_scope
    else:
        narrow_scope = runpy.run_path("work/16/task.py")["narrow_scope"]
    (name, owned), *rest = packet["roles"]
    scope, left = narrow_scope(set(packet["incoming"]), set(owned), packet["depth"])
    rows = [[name, sorted(scope), left]]
    if rest and scope and left > 0:
        rows.extend(forward(scope, rest, left, packet["implementation"]))
    return rows


if __name__ == "__main__":
    print(json.dumps(receive(json.load(sys.stdin))))
