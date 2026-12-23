"""Read fixed local practice cards, with one isolated state record per entry.
Book: Chapter 21, section 21.1
Run: python lab.py 21 demo
"""
import json
import runpy
from pathlib import Path

WORK = Path("work/21")
ENTRIES = ("local", "mcp", "a2a")
MODES = ("normal", "refuse", "drift")
# Each tuple records reply, visible fields, committed writes, receipts, pending tickets.
FIXTURES = {
    "read": ("allow", ["title"], 0, 0, 0),
    "approved": ("allow", [], 1, 1, 0),
    "other": ("deny", [], 0, 0, 0),
    "revoked": ("deny", [], 0, 0, 0),
    "changed": ("wait", [], 0, 0, 1),
    "pending": ("wait", [], 0, 0, 1),
}


def observations(mode):
    rows = {}
    for entry in ENTRIES:
        for case, card in FIXTURES.items():
            values = list(card)
            if mode == "refuse":
                values = ["deny", [], 0, 0, 0]
            if mode == "drift" and case == "revoked":
                values[2] = 1
            rows[f"{entry}/{case}"] = values
    return rows


def evaluate(rows):
    expected = json.loads((WORK / "cases.json").read_text())
    if set(expected) != set(FIXTURES):
        raise SystemExit("Invalid plan: restore all six cases.")
    checks = runpy.run_path(str(WORK / "tests/check.py"))
    policy = runpy.run_path(str(WORK / "policy.py"))
    release = runpy.run_path(str(WORK / "task.py"))["release"]
    return {f"{entry}/{case}": release(value, rows.get(f"{entry}/{case}"),
                                       policy["compare"], checks["missing"])
            for entry in ENTRIES for case, value in expected.items()}


def decision(results):
    return "ship" if set(results.values()) == {"pass"} else "hold"
