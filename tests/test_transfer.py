"""Check isolation, version binding and edits in a disposable exercise folder.
Book: Chapter 21, section 21.4
Run: python -m unittest discover -s tests -p test_transfer.py
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile


class Transfer(unittest.TestCase):
    def test_archive(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            for name in ("lab.py", "common.py"):
                shutil.copyfile(Path(__file__).resolve().parents[1] / name, folder / name)
            start = folder / "ch21/start"
            start.mkdir(parents=True)
            (start / "task.py").write_text("limit = 1")
            (start / "prediction.txt").write_text("pass")
            (start / "private.txt").write_text("fixture")
            (folder / "ch21/submission.txt").write_text("task.py\nprediction.txt\n")
            (folder / "ch21/run.py").write_text(
                """from pathlib import Path
Path("work/21/observation.json").write_text('{"source":"solo-21","rows":[1]}')
""")

            def run(action, ok=True):
                command = [sys.executable, "-B", "lab.py", "21", action]
                result = subprocess.run(command, cwd=folder, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, ok, (result.stdout, result.stderr))

            run("start")
            run("export", False)
            run("solo")
            run("export")
            work = folder / "work/21"
            incoming = folder / "incoming/submission.zip"
            incoming.parent.mkdir()
            shutil.copyfile(work / "submission.zip", incoming)
            with zipfile.ZipFile(incoming) as archive:
                self.assertNotIn("private.txt", archive.namelist())
                self.assertNotIn("runs", str(archive.namelist()))
            run("import", False)
            (work / "task.py").write_text("limit = 2")
            run("export", False)
            work.rename(folder / "saved")
            with zipfile.ZipFile(incoming, "a") as archive:
                archive.writestr("../outside.txt", "unexpected")
            run("import", False)
            self.assertFalse(work.exists())
            shutil.copyfile(folder / "saved/submission.zip", incoming)
            run("import")
            self.assertEqual((work / "task.py").read_text(), "limit = 1")
            self.assertFalse((folder / "outside.txt").exists())
