"""Exercise a trusted exporter with fixed local fixtures.
Book: Chapter 12, section 12.1
Run: python ch12/run.py demo
"""
import json
import sys
from pathlib import Path
from broker import inspect

work = Path("work/12")
full = ["input:read", "slot:create"]


def show(row):
    print(f"{row['document']} {row['action']}: handles={','.join(row['handles'])} "
          f"input={row['input']} decision={row['decision']}")
    print(f"  changed={','.join(row['changed']) or '-'} "
          f"original_same={row['original']} neighbor_same={row['neighbor']} "
          f"output={row['output'] or '-'}")


def main(action, variant):
    if action == "demo":
        data = json.loads((work / "observation.json").read_text())
        print("Prior:", data["source"], "rows:", len(data["rows"]))
        print("First record fields:", ", ".join(sorted(data["rows"][0])))
        show(inspect("Atlas", full, "create"))
        return
    grants = (work / "case.txt").read_text().splitlines()
    expected = ["input:read"] if action == "vary" else full
    if grants != expected:
        sys.exit("Check the resource inventory in case.txt for this step.")
    if action in ("build", "vary"):
        show(inspect("Atlas", grants, "create"))
        return
    if action != "solo":
        sys.exit("Choose demo, build, vary or solo.")
    rows = [inspect("Birch", grants, "create", occupied=variant),
            inspect("Birch", grants, "overwrite")]
    predicted = (work / "prediction.txt").read_text().split()
    if predicted != [r["decision"] for r in rows]:
        sys.exit("Predict both decisions in prediction.txt.")
    for row in rows:
        show(row)
    if not variant:
        (work / "observation.json").write_text(json.dumps(
            dict(source="solo-12", rows=rows), indent=2))


if __name__ == "__main__":
    main(sys.argv[1], "--variant" in sys.argv)
