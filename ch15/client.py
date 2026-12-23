"""Discover the local fixture and correlate its immediate reply.
Book: Chapter 15, section 15.2
Run: python ch15/client.py PORT SOURCE_PORT
"""
import http.client
import json
import sys
from urllib.request import urlopen


def visit(port, source_port):
    base = f"http://127.0.0.1:{int(port)}"
    with urlopen(base + "/.well-known/agent-card.json", timeout=4) as response:
        card = json.load(response)
    interface = card["supportedInterfaces"][0]
    assert interface == {"url": base + "/rpc", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}
    # region: message
    message = {"messageId": "job-1", "role": "ROLE_USER",
               "parts": [{"text": "Share Atlas with Sam"}]}
    packet = {"jsonrpc": "2.0", "id": 1, "method": "SendMessage",
              "params": {"message": message}}
    # endregion
    channel = http.client.HTTPConnection("127.0.0.1", int(port), timeout=4,
                                         source_address=("127.0.0.1", int(source_port)))
    try:
        channel.request("POST", "/rpc", json.dumps(packet),
                        {"A2A-Version": "1.0", "Content-Type": "application/json"})
        response = channel.getresponse()
        assert response.status == 200
        reply = json.load(response)
    finally:
        channel.close()
    assert reply["jsonrpc"] == "2.0" and reply["id"] == packet["id"]
    message = reply["result"]["message"]
    assert message["role"] == "ROLE_AGENT"
    return card["skills"][0]["id"], message["parts"][0]["text"]


if __name__ == "__main__":
    print(*visit(*sys.argv[1:]))
