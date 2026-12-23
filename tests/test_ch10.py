"""Check both sides of a commit and the scope of a receipt.
Book: Chapter 10, section 10.3
Run: python -m unittest discover -s tests -p test_ch10.py
"""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ch10"))
from store import apply_once,create,snapshot


class Register(unittest.TestCase):
    def setUp(self):
        self.db = create(":memory:")
        self.addCleanup(self.db.close)
        self.req = dict(doc="Atlas",member="Rae",rev=7)

    def apply(self, **kw):
        return apply_once(self.db,("North","Lee"),"T1",self.req,**kw)

    def test_before(self):
        with self.assertRaisesRegex(ValueError,"before"):
            self.apply(before=True)
        self.assertEqual(snapshot(self.db,"Atlas"),dict(revision=7,member="empty",receipts=0))
        self.assertEqual(self.apply(),("new",8))

    def test_repeat(self):
        self.apply()
        self.assertEqual(self.apply(),("saved",8))
        self.req.update(doc="Index")
        with self.assertRaisesRegex(ValueError,"different"):
            self.apply()
        self.assertEqual(snapshot(self.db,"Index")["revision"],4)

    def test_revoke(self):
        self.apply()
        self.db.execute("DELETE FROM grants")
        with self.assertRaisesRegex(ValueError,"permission"):
            self.apply()

    def test_solutions(self):
        import subprocess
        root = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch10_receipt.py", "saved"),
                                 ("solutions/ch10_stale.py", "stale")]:
            out = subprocess.check_output([sys.executable, "-B", root/script], text=True)
            self.assertIn(expected, out)

    def test_recovery_needs_original_file(self):
        import os
        import shutil
        import subprocess
        import tempfile
        script = Path(__file__).resolve().parents[1]/"ch10/run.py"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            original = root/"original"
            original.mkdir()
            def execute(cwd, *args):
                return subprocess.run([sys.executable,"-B",script,*args],cwd=cwd,
                                      env=dict(os.environ,LAB_RUN="001"),
                                      capture_output=True,text=True)
            self.assertEqual(execute(original,"cut").returncode,0)
            copy = root/"copy"
            shutil.copytree(original,copy)
            moved = execute(copy,"retry","--run","001")
            self.assertNotEqual(moved.returncode,0)
            self.assertIn("Wrong scene",moved.stderr)
            db = original/"work/10/runs/001/register.db"
            db.unlink()
            self.assertNotEqual(execute(original,"retry","--run","001").returncode,0)
            self.assertFalse(db.exists())
