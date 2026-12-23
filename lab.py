"""Prepare isolated exercises and keep a read-only history of the printed evidence.
Book: Chapter 1, section 1.2
Run: python lab.py check
"""
import argparse
from common import ACTIONS, EXTRA, signature, transfer, verify
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
CHAPTERS = [f"{i:02}" for i in range(1, 25)]


def check() -> None:
    if sys.version_info < (3, 12):
        raise SystemExit("Use Python 3.12. Check the interpreter path.")
    for chapter in CHAPTERS:
        if not (ROOT / f"ch{chapter}" / "run.py").is_file():
            raise SystemExit("Missing chapter files. Extract the entire ZIP first.")
    with tempfile.TemporaryDirectory(dir=ROOT), sqlite3.connect(":memory:") as database:
        database.execute("SELECT 1")
    print("Ready: Python, SQLite, writable folder, chapters 01-24.")


def prepare(folder: Path, chapter: str, previous: str | None, fresh: bool) -> None:
    if previous:
        if chapter == "01" or previous != f"{int(chapter)-1:02}":
            raise SystemExit("Use the immediately preceding chapter.")
        source = WORK / previous
        verify(source, previous)
    if folder.exists():
        if not fresh:
            raise SystemExit(f"Already started. Keep this folder or run {chapter} fresh.")
        backup = Path(tempfile.mkdtemp(dir=WORK, prefix=f"saved-{chapter}-")) / chapter
        folder.rename(backup)
        print(f"Previous work: {backup.relative_to(ROOT)}")
    shutil.copytree(ROOT / f"ch{chapter}" / "start", folder, ignore=shutil.ignore_patterns("__pycache__"))
    if previous:
        shutil.copyfile(WORK / previous / "observation.json", folder / "observation.json")
    print(f"Ready: work/{chapter}/")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chapter", choices=["check", *CHAPTERS])
    parser.add_argument("action", nargs="?", choices="start fresh demo inspect vary build solo replay".split() + sorted(ACTIONS))
    parser.add_argument("--from", dest="previous")
    parser.add_argument("--run")
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    chapter, action = args.chapter, args.action
    if Path.cwd().resolve() != ROOT:
        parser.error("Change to the directory containing lab.py.")
    if chapter == "check":
        check()
        return
    if not action:
        parser.error("Choose an action. Try start.")
    folder = WORK / chapter
    numbered = {"inspect", "bridge-retry", "retry", "recover", "rerun", "resume", "verify"}
    if args.previous is not None and action not in ("start", "fresh"):
        parser.error("Use --from only when preparing an exercise.")
    if args.run is not None and (action not in numbered or not args.run.isdecimal()):
        parser.error("Check the chapter, action and numeric run ID.")
    if action == "replay" and chapter != "03":
        parser.error("The optional recording check belongs to chapter 3.")
    if action in ACTIONS and action not in EXTRA.get(chapter, set()):
        parser.error("This action belongs to another chapter.")
    if args.variant and action != "solo":
        parser.error("Use --variant with solo.")
    if action in ("start", "fresh"):
        prepare(folder, chapter, args.previous, action == "fresh")
        return
    if action in ("export", "import"):
        transfer(folder, chapter, action)
        return
    if action == "retest":
        verify(folder, chapter)
    if not folder.is_dir():
        parser.error(f"Run {chapter} start first.")
    runs = folder / "runs"
    last = max((int(p.name) for p in runs.glob("*") if p.name.isdecimal()), default=0)
    if action == "inspect":
        saved = [int(p.parent.name) for p in runs.glob("*/result.txt") if p.parent.name.isdecimal()]
        requested = args.run or str(max(saved, default=0))
        if not requested.isdecimal() or not (runs / f"{int(requested):03}" / "result.txt").is_file():
            parser.error("No such run. Try demo first.")
        print((runs / f"{int(requested):03}" / "result.txt").read_text(encoding="utf-8"), end="")
        return
    command = [sys.executable, "-B", f"ch{chapter}/run.py", action]
    if action.startswith("bridge-"):
        command = [sys.executable, "-B", "bridge.py", chapter, action]
    if args.run:
        command.extend(["--run", args.run])
    if args.variant:
        command.append("--variant")
    result = subprocess.run(command, env=dict(os.environ, PYTHONUTF8="1", LAB_RUN=f"{last+1:03}"), stdout=subprocess.PIPE)
    sys.stdout.write(result.stdout.decode("utf-8"))
    if result.returncode:
        raise SystemExit(result.returncode)
    run = runs / f"{last+1:03}"
    run.mkdir(parents=True, exist_ok=True)
    (run / "result.txt").write_bytes(result.stdout)
    if action == "solo" and not args.variant:
        (folder / "handoff.json").write_text(json.dumps(signature(folder, chapter)), encoding="utf-8")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Check your files and permissions: {error}") from None
