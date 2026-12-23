"""Release each local receiver only after committing the selected change.
Book: Chapter 16, section 16.3
Run: python lab.py 16 vary
"""
from concurrent.futures import ThreadPoolExecutor
import http.client
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from receiver import a2a_packet, mcp_packet
from register import can_write, commit, initialize, inspect, revoke


def send_http(port):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=8)
    try:
        connection.request("POST", "/rpc", json.dumps(a2a_packet()),
                           {"A2A-Version": "1.0", "Content-Type": "application/json"})
        response = json.load(connection.getresponse())
        return response["result"]["message"]["parts"][0]["text"]
    finally:
        connection.close()


def remote(route, path, moment):
    command = [sys.executable, str(Path(__file__).with_name("receiver.py")), route, str(path)]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True) as child, ThreadPoolExecutor() as pool:
        try:
            if route == "a2a":
                future = pool.submit(send_http, int(child.stdout.readline()))
            else:
                child.stdin.write(json.dumps(mcp_packet()) + "\n")
                child.stdin.flush()
            if child.stderr.readline().strip() != "accepted":
                raise RuntimeError("Missing receiver acceptance")
            if moment == "queued":
                revoke(path)
            read = inspect(path)["title"]
            child.stdin.write("release\n")
            child.stdin.flush()
            if route == "a2a":
                return future.result(), read
            return json.loads(child.stdout.readline())["result"]["content"][0]["text"], read
        finally:
            if child.poll() is None:
                child.terminate()


def timing(route, moment):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "atlas.db"
        initialize(path)
        if moment == "before":
            revoke(path)
        admitted = can_write(path)
        if not admitted:
            result, read = "coordinator", inspect(path)["title"]
        elif route == "local":
            if moment == "queued":
                revoke(path)
            read = inspect(path)["title"]
            result = commit(path)
        else:
            result, read = remote(route, path, moment)
        return dict(route=route, accepted=admitted, read=read, stop=result, **inspect(path))
