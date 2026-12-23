"""Serve the single local teaching connection on standard streams.
Book: Chapter 14, section 14.2
Run: python lab.py 14 demo
"""
import json
import sys
from desk import VERSION, apply, card


def serve(path, session, catalog):
    phase = "start"
    for line in sys.stdin:
        msg = json.loads(line)
        method = msg["method"]
        params = msg.get("params", {})
        if method == "notifications/initialized" and phase == "agreed":
            phase = "ready"
            continue
        if method == "initialize" and phase == "start":
            result = dict(protocolVersion=VERSION, capabilities={"tools": {}},
                          serverInfo={"name": "atlas-desk", "version": "1"})
            phase = "agreed"
        elif method == "tools/list" and phase == "ready":
            items = [card("title"), card("share")]
            if catalog == "changed":
                schema = items[1]["inputSchema"]
                schema["required"].append("edition")
                schema["properties"]["edition"] = {"type": "integer"}
            result = {"tools": items}
        elif method == "tools/call" and phase == "ready":
            reply = apply(path, session, params["name"], params["arguments"])
            result = {"content": [{"type": "text", "text": reply}], "isError": reply == "denied"}
        else:
            if "id" in msg:
                print(json.dumps(dict(jsonrpc="2.0", id=msg["id"],
                                      error={"code": -32601, "message": "Unavailable method"})), flush=True)
            continue
        print(json.dumps(dict(jsonrpc="2.0", id=msg["id"], result=result)), flush=True)


if __name__ == "__main__":
    serve(*sys.argv[1:])
