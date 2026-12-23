"""Accept one fixed local teaching call, signal acceptance, and await release.
Book: Chapter 16, section 16.3
Run: python lab.py 16 vary
"""
import json
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from register import commit


def accepted(path):
    print("accepted", file=sys.stderr, flush=True)
    if sys.stdin.readline().strip() != "release":
        raise ValueError("Missing release")
    return commit(path)


class Desk(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        packet = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if (self.path != "/rpc" or self.headers.get("A2A-Version") != "1.0" or
                packet != a2a_packet()):
            return self.send_error(400)
        result = accepted(self.server.path)
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "result": {"message": {
            "messageId": "reply", "role": "ROLE_AGENT", "parts": [{"text": result}]}}}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def a2a_packet():
    return {"jsonrpc": "2.0", "id": 1, "method": "SendMessage", "params": {"message": {
        "messageId": "job-1", "role": "ROLE_USER", "parts": [{"text": "share-Sam"}]}}}


def mcp_packet():
    return {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "share", "arguments": {"member": "Sam"}}}


if __name__ == "__main__":
    route, path = sys.argv[1:]
    if route == "mcp":
        if json.loads(sys.stdin.readline()) != mcp_packet():
            sys.exit("Unexpected tool call")
        answer = accepted(path)
        print(json.dumps({"jsonrpc": "2.0", "id": 1, "result": {
            "content": [{"type": "text", "text": answer}]}}), flush=True)
    else:
        with HTTPServer(("127.0.0.1", 0), Desk) as server:
            server.path = path
            print(server.server_port, flush=True)
            server.handle_request()
