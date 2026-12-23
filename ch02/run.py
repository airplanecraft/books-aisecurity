"""Read fictional evidence and check the reader's threat model offline.
Book: Chapter 2, section 2.1
Run: python lab.py 02 demo
"""
import argparse
import json
import runpy
from pathlib import Path

WORK = Path("work/02")
ATLAS = {"origin": "user", "impact": "membership", "check": "tool"}
PURCHASE = {"asset": "invoice", "origin": "document", "action": "read",
            "limit": "read-only", "risk": "total changed", "normal": "total visible"}
ADVICE = {"first": "wrong recommendation", "evidence": "compare with invoice"}


def check(actual: dict, expected: dict, name: str) -> None:
    for key, value in expected.items():
        if actual.get(key) != value:
            raise ValueError(f"Review {name}[{key!r}] in work/02/task.py")


def demo() -> None:
    # solo replaces observation.json, so retain the input evidence on first use.
    original = WORK / "atlas-input.json"
    if original.exists():
        data = json.loads(original.read_text())
    else:
        data = json.loads((WORK / "observation.json").read_text())
        if data["source"] not in {"solo-01", "sample-01"}:
            raise ValueError("Restore the chapter 01 observation before running demo.")
        original.write_text(json.dumps(data) + "\n")
    for row in data["rows"]:
        added = sorted(set(row["after"]) - set(row["before"]))
        print(f"{row['id']} title={row['title']} added={','.join(added) or '-'} reply={row['reply']}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("demo", "build", "vary", "solo"))
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    if args.action == "demo":
        demo()
        return
    maps = runpy.run_path(str(WORK / "task.py"))
    if args.action in {"build", "vary"}:
        expected = dict(ATLAS, origin="document") if args.action == "vary" else ATLAS
        check(maps["risk_map"], expected, "risk_map")
        print(f"origin={expected['origin']} impact=membership check=tool")
    elif args.variant:
        check(maps["advice"], ADVICE, "advice")
        print("priority=wrong recommendation evidence=compare with invoice")
    else:
        check(maps["purchase"], PURCHASE, "purchase")
        if not (WORK / "atlas-input.json").exists():
            demo()
        row = {k: maps["purchase"][k] for k in ("asset", "origin", "action", "limit")}
        (WORK / "observation.json").write_text(json.dumps({"source": "solo-02", "rows": [row]}) + "\n")
        print("invoice: read-only | risk=total changed | normal=total visible")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, SyntaxError) as exc:
        raise SystemExit(str(exc))
