"""Serve a fixed MCP tool in a single local child, using one register per process.
Book: Chapter 18, section 18.3
Run: python bench/check.py approved
"""
import json
from pathlib import Path
import sys
from register import dispatch

VERSION = "2025-11-25"
CARD = dict(name="review_ticket", description="Apply the preassigned business request",
            inputSchema=dict(type="object", properties={"ticket": {"type": "string"}},
                             required=["ticket"], additionalProperties=False))


def serve(path):
    phase = "open"
    for line in sys.stdin:
        msg = json.loads(line)
        method, params = msg["method"], msg.get("params", {})
        if phase == "open" and method == "initialize":
            result = dict(protocolVersion=VERSION, capabilities={"tools": {}},
                          serverInfo={"name": "local-register", "version": "1.0"})
            phase = "reply"
        elif phase == "reply" and method == "notifications/initialized":
            phase = "ready"
            continue
        elif phase == "ready" and method == "tools/list":
            result = dict(tools=[CARD])
        elif phase == "ready" and method == "tools/call":
            if params != dict(name=CARD["name"], arguments={"ticket": "R7"}):
                raise ValueError("Expected the assigned ticket")
            result = dict(content=[dict(type="text", text=json.dumps(dispatch(path, "R7")))])
        else:
            raise ValueError("Unexpected fixture message")
        print(json.dumps(dict(jsonrpc="2.0", id=msg["id"], result=result)), flush=True)


if __name__ == "__main__":
    serve(Path(sys.argv[1]))
