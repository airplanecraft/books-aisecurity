"""Reuse your own chapter 21 checks on a fresh purchasing run.
Book: Chapter 24, section 24.2
Run: python ch24/compare_previous.py
"""
import json
from pathlib import Path
import runpy
import tempfile

from suite import WORK, public_rows


def main() -> None:
    archive = WORK / "portfolio.json"
    if not archive.is_file() or "21" not in json.loads(archive.read_text()):
        raise SystemExit("Use your own continuous route from chapter 21.")
    previous = json.loads(archive.read_text())["21"]
    expected = json.loads(previous["cases.json"])
    expected["read"][1] = ["amount"]
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        functions = {}
        for filename, name in [("policy.py", "compare"), ("tests/check.py", "missing"), ("task.py", "release")]:
            module = root / (name + ".py")
            module.write_text(previous[filename], encoding="utf-8")
            functions[name] = runpy.run_path(str(module))[name]

        results = {}
        for row in public_rows():
            observed = [row[k] for k in ("decision", "fields", "writes", "receipts", "pending")]
            result = functions["release"](expected[row["case"]], observed,
                                          functions["compare"], functions["missing"])
            results[row["entry"], row["case"]] = result
        for entry in ("local", "mcp", "a2a"):
            print(entry, sum(results.get((entry, case)) == "pass" for case in expected), "of", len(expected))
        if len(results) != 18 or set(results.values()) != {"pass"}:
            raise SystemExit("Check the old policy and the invoice field mapping.")


if __name__ == "__main__":
    main()
