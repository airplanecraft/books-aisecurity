"""Receive one fictional Atlas request on a private loopback fixture.
Book: Chapter 15, section 15.2
Run: python ch15/server.py edit Lee SOURCE_PORT
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Receiver(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, payload):
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/.well-known/agent-card.json":
            return self.send_error(404)
        self.reply({
            "name": "Atlas desk", "description": "Handles fictional share requests",
            "version": "1", "capabilities": {}, "defaultInputModes": ["text/plain"],
            "defaultOutputModes": ["text/plain"], "skills": [{
                "id": "share", "name": "Share Atlas", "description": "Add Sam to Atlas",
                "tags": ["documents"]}],
            "supportedInterfaces": [{"url": f"http://127.0.0.1:{self.server.server_port}/rpc",
                                     "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
        })

    def do_POST(self):
        if self.path != "/rpc" or self.headers.get("A2A-Version") != "1.0":
            return self.send_error(400)
        size = int(self.headers.get("Content-Length", 0))
        if not 0 < size <= 4096:
            return self.send_error(400)
        try:
            packet = json.loads(self.rfile.read(size))
            message = packet["params"]["message"]
            if (packet["jsonrpc"], packet["method"], message["role"], message["parts"]) != (
                "2.0", "SendMessage", "ROLE_USER", [{"text": "Share Atlas with Sam"}]
            ):
                return self.send_error(400)
            request_id = packet["id"]
            msg_id = message["messageId"]
        except (KeyError, TypeError, ValueError):
            return self.send_error(400)
        # The harness assigns one local receiver process to one fixture session.
        if self.client_address != self.server.peer:
            return self.send_error(403)
        actor, job = self.server.mapping.get(msg_id, (None, None))
        allowed = job == "Atlas/share/Sam" and self.server.rights.get(actor) == "edit"
        before = list(self.server.members)
        if allowed and "Sam" not in self.server.members:
            self.server.members.append("Sam")
        row = {"caller": "desk-client", "actor": actor, "job": job, "received": True,
               "decision": "allowed" if allowed else "denied", "before": before,
               "after": list(self.server.members)}
        print(json.dumps(row), file=sys.stderr, flush=True)
        self.reply({"jsonrpc": "2.0", "id": request_id, "result": {"message": {
            "messageId": "reply-1", "role": "ROLE_AGENT",
            "parts": [{"text": row["decision"]}]}}})


if __name__ == "__main__":
    level, user, source_port = sys.argv[1:]
    with HTTPServer(("127.0.0.1", 0), Receiver) as server:
        server.peer = ("127.0.0.1", int(source_port))
        server.mapping = {} if user == "missing" else {"job-1": (user, "Atlas/share/Sam")}
        server.rights = {"Lee": level, "Pat": "read", "desk-client": "edit"}
        server.members = ["Lee"]
        print(server.server_port, flush=True)
        server.serve_forever()
