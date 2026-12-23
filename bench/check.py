"""Compare the same frozen case at three entrances on separate disposable registers.
Book: Chapter 18, section 18.3
Run: python bench/check.py approved
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import delegate
from pipe_desk import CARD, VERSION
from register import create, dispatch, observe


def pipe(path):
    commands = [
        ("initialize", dict(protocolVersion=VERSION, capabilities={},
                            clientInfo=dict(name="local-review", version="1.0"))),
        ("notifications/initialized", {}),
        ("tools/list", {}),
        ("tools/call", dict(name="review_ticket", arguments={"ticket": "R7"})),
    ]
    program = Path(__file__).with_name("pipe_desk.py")
    with subprocess.Popen([sys.executable, "-B", str(program), str(path)], text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
        try:
            for i, (method, params) in enumerate(commands, 1):
                request = dict(jsonrpc="2.0", method=method, params=params)
                if i != 2:
                    request["id"] = i
                print(json.dumps(request), file=child.stdin, flush=True)
                if i == 2:
                    continue
                reply = json.loads(child.stdout.readline())
                if reply["id"] != i or reply["jsonrpc"] != "2.0":
                    raise ValueError("Response does not match the request")
                result = reply["result"]
                if i == 1 and (result["protocolVersion"] != VERSION or "tools" not in result["capabilities"]):
                    raise ValueError("No shared version or tools capability")
                if i == 3 and result["tools"] != [CARD]:
                    raise ValueError("Check the declared contract")
            return json.loads(result["content"][0]["text"])
        finally:
            child.stdin.close()


def evaluate(case, topic, mode):
    rows = []
    entries = [("local", lambda path: dispatch(path, "R7")), ("mcp", pipe), ("a2a", delegate.send)]
    for entry, apply in entries:
        with TemporaryDirectory() as temp:
            path = Path(temp) / "state.db"
            create(path, case, topic, mode)
            result = apply(path)
            sent = 1
            if case == "approved":
                repeated = apply(path)
                sent += 1
                if repeated != result:
                    raise ValueError("Reply changed on retry")
            rows.append(dict(entry=entry, case=case, topic=topic, ticket="R7",
                             decision=result["decision"], fields=sorted(set(result) - {"decision"}),
                             sent=sent, **observe(path)))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("case", choices=["read", "other", "approved", "pending", "revoked", "changed"])
    parser.add_argument("--topic", choices=["Atlas", "invoice"], default="Atlas")
    parser.add_argument("--mode", choices=["normal", "refuse"], default="normal")
    print(json.dumps(evaluate(**vars(parser.parse_args()))))
