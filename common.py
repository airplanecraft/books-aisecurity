"""Move selected practice files between two trusted local copies without importing Python.
Book: Chapter 21, section 21.4
Run: python lab.py 21 export
"""
from pathlib import Path
import hashlib
import json
import shutil
import tempfile
from zipfile import BadZipFile, ZipFile

EDITION = "2026-12"
ROOT = Path(__file__).resolve().parent
EXTRA = {"09": {"figure"}, "10": {"cut", "before", "retry"}, "23": {"pause", "recover"}}
for number in ("21", "24"):
    EXTRA[number] = {"batch", "resume", "verify", "rerun"}
for number in ("21", "23", "24"):
    EXTRA[number].update({"export", "import", "retest"})
for number in ("14", "17", "18"):
    EXTRA[number] = {"bridge-cut", "bridge-before", "bridge-retry", "bridge-paths"}
ACTIONS = set.union(*EXTRA.values())


def files(chapter: str) -> list[str]:
    path = ROOT / f"ch{chapter}" / "submission.txt"
    names = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    return ["observation.json", "portfolio.json", *names]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(folder: Path, name: str) -> bytes:
    path = folder / name
    if path.resolve() != path or not path.is_file() or not path.is_relative_to(folder):
        raise SystemExit("Missing or redirected file. Start from a clean copy.")
    return path.read_bytes()


def signature(folder: Path, chapter: str) -> dict:
    hashes = {name: digest(read(folder, name)) for name in files(chapter)}
    content = json.loads(read(folder, "observation.json"))
    if content.get("source") != f"solo-{chapter}" or not content.get("rows"):
        raise SystemExit(f"Missing evidence. Repeat {chapter} solo.")
    return {"chapter": chapter, "edition": EDITION, "sha256": hashes["observation.json"], "files": hashes}


def verify(folder: Path, chapter: str) -> None:
    if not (folder / "handoff.json").is_file():
        raise SystemExit(f"Complete {chapter} solo first.")
    if signature(folder, chapter) != json.loads(read(folder, "handoff.json")):
        raise SystemExit(f"Evidence changed. Repeat {chapter} solo or start without --from.")


def transfer(folder: Path, chapter: str, action: str) -> None:
    names = files(chapter) + ["handoff.json"]
    if len(names) <= 3:
        raise SystemExit("Missing submission list. Check your copy.")
    if action == "export":
        verify(folder, chapter)
        with tempfile.TemporaryDirectory(dir=folder) as temporary:
            output = Path(temporary) / "submission.zip"
            with ZipFile(output, "w") as archive:
                for name in names:
                    archive.writestr(name, read(folder, name))
            output.replace(folder / "submission.zip")
        print(f"Saved work/{chapter}/submission.zip")
        return
    if folder.exists():
        raise SystemExit("Use a clean directory for import.")
    folder.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temporary:
        staging = Path(temporary) / chapter
        shutil.copytree(ROOT / f"ch{chapter}" / "start", staging)
        try:
            with ZipFile(ROOT / "incoming/submission.zip") as archive:
                if sorted(archive.namelist()) != sorted(names):
                    raise SystemExit("Unexpected files. Check the chapter and edition.")
                for name in names:
                    if archive.getinfo(name).file_size > 2_000_000:
                        raise SystemExit("Unexpected size. Use a fresh local export.")
                    dest = staging / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(archive.read(name))
        except BadZipFile:
            raise SystemExit("Damaged submission. Copy the original ZIP again.") from None
        verify(staging, chapter)
        staging.rename(folder)
    print(f"Imported {EDITION} work/{chapter}/")

def inherit(source: Path, folder: Path) -> None:
    for name in ("observation.json", "portfolio.json"):
        (folder / name).write_bytes(read(source, name))


def seal(folder: Path, chapter: str) -> dict:
    path = folder / "portfolio.json"
    prior = json.loads(read(folder, "portfolio.json")) if path.exists() else {}
    snapshot = {}
    for name in ("task.py", "tests/check.py", "policy.py", "cases.json", "policy.json", "blind.json"):
        if (folder / name).is_file():
            snapshot[name] = read(folder, name).decode("utf-8")
    prior[chapter] = snapshot
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        output = Path(temp) / "portfolio.json"
        output.write_text(json.dumps(prior, indent=2), encoding="utf-8")
        output.replace(path)
    return signature(folder, chapter)
