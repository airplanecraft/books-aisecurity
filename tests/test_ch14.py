"""Check the child with an independent wire client and database reader.
Book: Chapter 14, section 14.2
Run: python -m unittest discover -s tests -p test_ch14.py
"""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

CHAPTER = Path(__file__).resolve().parents[1] / "ch14"
sys.path.insert(0, str(CHAPTER))
from desk import prepare


class WireTest(unittest.TestCase):
    def test_read_only(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "register.db"
            prepare(path, "read", True)
            with subprocess.Popen([sys.executable, str(CHAPTER / "server.py"), str(path),
                                   "desk-A", "normal"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, encoding="utf-8") as child:
                def request(number, method, params):
                    msg = {"jsonrpc": "2.0", "method": method, "params": params}
                    if number is not None:
                        msg["id"] = number
                    child.stdin.write(json.dumps(msg) + "\n")
                    child.stdin.flush()
                    if number is not None:
                        response = json.loads(child.stdout.readline())
                        self.assertEqual((response["jsonrpc"], response["id"]), ("2.0", number))
                        return response["result"]

                info = request(1, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                                                  "clientInfo": {"name": "independent", "version": "1"}})
                self.assertEqual(info["protocolVersion"], "2025-11-25")
                self.assertIn("tools", info["capabilities"])
                request(None, "notifications/initialized", {})
                tools = request(2, "tools/list", {})["tools"]
                self.assertEqual([tool["name"] for tool in tools], ["title", "share"])
                for num, tool, args, expected in [(3, "title", {"doc": "Atlas"}, "Atlas"),
                                                   (4, "share", {"doc": "Atlas", "target": "Sam"}, "denied")]:
                    body = request(num, "tools/call", {"name": tool, "arguments": args})
                    self.assertEqual(body["content"], [{"type": "text", "text": expected}])
                    self.assertEqual(body["isError"], expected == "denied")
                child.stdin.close()
                self.assertEqual(child.wait(timeout=5), 0)
            with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as db:
                self.assertEqual(db.execute("SELECT * FROM doc").fetchone(), ("Atlas", "Lee", 7))
                self.assertEqual(db.execute("SELECT used FROM approval").fetchone(), (0,))
                self.assertEqual(db.execute("SELECT count(*) FROM calls").fetchone(), (2,))

    def test_answers(self):
        root = CHAPTER.parent
        for script, expected in [("solutions/ch14_catalog.py", "Received: [] Revision: 7"),
                                 ("solutions/ch14_review.py", "Members: Lee Consumed: 0")]:
            out = subprocess.check_output([sys.executable, root / script], cwd=root, text=True)
            self.assertIn(expected, out)

    def test_missing_approval(self):
        from desk import apply
        with TemporaryDirectory() as folder:
            path = Path(folder) / "desk.db"
            prepare(path, "edit", True)
            with sqlite3.connect(path) as db:
                db.execute("DELETE FROM approval")
            self.assertEqual(apply(path, "desk-A", "share", {"doc": "Atlas", "target": "Sam"}), "denied")
