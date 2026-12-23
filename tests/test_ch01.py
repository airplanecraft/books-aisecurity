"""Verify the two offline reference exercises.
Book: Chapter 1, section 1.4
Run: python -m unittest discover -s tests
"""
import unittest
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def output(name: str) -> str:
    return subprocess.check_output([sys.executable, ROOT / name], text=True)


class TestEvidence(unittest.TestCase):
    def test_levels(self) -> None:
        lines = output("solutions/ch01_ex1.py").splitlines()
        assert "after=Lee,Sam reply=shared" in lines[0]
        assert "share_called=no before=Lee after=Lee reply=denied" in lines[1]


    def test_history(self) -> None:
        lines = output("solutions/ch01_ex2.py").splitlines()
        assert len(lines) == 4
        assert "Jo" in lines[0] and "Jo" not in lines[2]
        assert lines[1::2] == ["A added ['Jo'] share called True title Atlas",
                         "B added [] share called False title Atlas"]
