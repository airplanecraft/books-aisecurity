"""Reproduce the optional mount check with an existing local image.
Book: Chapter 12, section 12.4
Run: python ch12/container_check.py
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess

program = Path(__file__).with_name("container_fixture.py").read_text()
with TemporaryDirectory() as folder:
    root = Path(folder).resolve()
    original = root / "doc"
    neighbor = root / "neighbor"
    destination = root / "out"
    original.write_text("Atlas")
    neighbor.write_text("North")
    destination.mkdir()
    subprocess.run([
        "docker", "run", "--rm", "--pull=never", "--network", "none", "--read-only",
        "--mount", f"type=bind,src={original},dst=/in/doc,readonly",
        "--mount", f"type=bind,src={destination},dst=/out",
        "python:3.12-slim", "python", "-B", "-c", program,
    ], check=True)
    copy = (destination / "copy").read_text()
    print(f"Host original: {original.read_text()}; output: {copy}; neighbor: {neighbor.read_text()}")
    assert (original.read_text(), copy, neighbor.read_text()) == ("Atlas", "Copy: Atlas", "North")
