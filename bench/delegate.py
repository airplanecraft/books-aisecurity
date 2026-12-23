"""Send an immediate A2A message to a preconfigured one-request loopback endpoint.
Book: Chapter 18, section 18.3
Run: python bench/check.py pending
"""
import json
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from register import dispatch


class Receiver(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.client_address != self.server.peer or self.path != "/rpc":
            return self.send_error(403)
        size = int(self.headers.get("Content-Length", 0))
        if self.headers.get("A2A-Version") != "1.0" or not 0 < size <= 4096:
            return self.send_error(400)
        request = json.loads(self.rfile.read(size))
        if request.get("method") != "SendMessage" or request.get("jsonrpc") != "2.0":
            return self.send_error(400)
        message = request["params"]["message"]
        if message != {"messageId": "job", "role": "ROLE_USER", "parts": [{"text": "Review R7"}]}:
            return self.send_error(400)
        result = dispatch(self.server.path_to_db, self.server.assigned_ticket)
        reply = dict(messageId="result", role="ROLE_AGENT", parts=[{"text": json.dumps(result)}])
        payload = json.dumps(dict(jsonrpc="2.0", id=request["id"], result={"message": reply})).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def send(path):
    message = dict(messageId="job", role="ROLE_USER", parts=[{"text": "Review R7"}])
    call = dict(jsonrpc="2.0", id=71, method="SendMessage", params={"message": message})
    with HTTPServer(("127.0.0.1", 0), Receiver) as server:
        server.timeout = 4
        server.path_to_db = path
        server.assigned_ticket = "R7"
        client = HTTPConnection(*server.server_address, timeout=4)
        try:
            client.connect()
            server.peer = client.sock.getsockname()
            worker = Thread(target=server.handle_request, daemon=True)
            worker.start()
            client.request("POST", "/rpc", json.dumps(call),
                           {"A2A-Version": "1.0", "Content-Type": "application/json"})
            response = client.getresponse()
            if response.status != 200:
                raise ValueError("No successful transport response")
            reply = json.load(response)
            if reply["id"] != call["id"] or reply["result"]["message"]["role"] != "ROLE_AGENT":
                raise ValueError("Unexpected response")
            worker.join(4)
            return json.loads(reply["result"]["message"]["parts"][0]["text"])
        finally:
            client.close()
