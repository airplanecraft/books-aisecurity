"""Open a child, check its tool cards, and call two fixed operations.
Book: Chapter 14, section 14.2
Run: python lab.py 14 demo
"""
import json
from pathlib import Path
import subprocess
import sys
from desk import VERSION, card


def visit(path, operations, catalog="normal"):
    server = Path(__file__).with_name("server.py")
    command = [sys.executable, str(server), str(path), "desk-A", catalog]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          encoding="utf-8") as child:
        number = 0

        def send(method, params=None, notify=False):
            nonlocal number
            msg = {"jsonrpc": "2.0", "method": method}
            if params is not None:
                msg["params"] = params
            if not notify:
                number += 1
                msg["id"] = number
            child.stdin.write(json.dumps(msg) + "\n")
            child.stdin.flush()
            if not notify:
                reply = json.loads(child.stdout.readline())
                if reply.get("id") != number or reply.get("jsonrpc") != "2.0":
                    raise ValueError("Unmatched reply")
                return reply["result"]

        try:
            info = send("initialize", dict(protocolVersion=VERSION, capabilities={},
                                           clientInfo={"name": "atlas-reader", "version": "1"}))
            if info["protocolVersion"] != VERSION or "tools" not in info["capabilities"]:
                raise ValueError("Check the version and tools capability.")
            send("notifications/initialized", notify=True)
            offered = send("tools/list", {})["tools"]
            if offered != [card("title"), card("share")]:
                return []
            replies = []
            for name, args in operations:
                result = send("tools/call", {"name": name, "arguments": args})
                replies.append(result["content"][0]["text"])
            return replies
        finally:
            child.stdin.close()
