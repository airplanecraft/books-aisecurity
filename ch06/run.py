"""Compare the counter records for a ticket title.
Book: Chapter 6, section 6.1
Run: python ch06/run.py demo
"""
import argparse
import json
import runpy
from pathlib import Path

from recall import CATALOG, KEY, choose, read, stamp

WORK = Path("work/06")


def check(route):
    meta = stamp()
    cases = [meta, {}, dict(meta, source="summary"), dict(meta, owner="South"),
             dict(meta, ticket="18"), dict(meta, expires="30")]
    cases.extend({k: v for k, v in meta.items() if k != field} for field in meta)
    for entry in cases:
        for rights in ({KEY}, set(), {("South", "17")}):
            for version in (4, 5):
                for now in (29, 30, 31):
                    args = KEY, rights, version, entry, now
                    if route(*args) != choose(*args):
                        raise SystemExit("Check current permission, every stamp field and the clock.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["demo", "build", "vary", "solo"])
    parser.add_argument("--variant", action="store_true")
    args = parser.parse_args()
    file = WORK / "observation.json"
    if args.action == "demo":
        data = json.loads(file.read_text())
        print("Prior:", data["source"], "rows:", len(data["rows"]))
        print("Prior evidence fields:", ", ".join(sorted(data["rows"][0])))
        print("Message: read North 17 | Summary: yesterday's title")
        for (owner, ticket), (revision, title) in CATALOG.items():
            print(owner, ticket, "revision", revision, "|", title)
        print("Current readable: North 17")
        route = choose
    else:
        route = runpy.run_path(str(WORK / "task.py"))["choose"]
        check(route)
    now = 29
    granted = True
    revision = 4
    if args.action == "vary":
        clock = (WORK / "clock.txt").read_text().strip()
        if clock not in {"before", "edge"}:
            raise SystemExit("Choose before or edge in clock.txt.")
        now = 30 if clock == "edge" else 29
    if args.action == "solo":
        granted = args.variant
        revision = 5 if args.variant else 4
        name = "variant.txt" if args.variant else "prediction.txt"
        expected = "register 0 1" if args.variant else "stop 0 0"
        if (WORK / name).read_text().strip() != expected:
            raise SystemExit(f"Predict route, cache reads and register reads in {name}.")
    row = read(route, now, granted, revision)
    print(f"tick={now} allowed={granted} current={revision} saved=4")
    print("route={route} cache={cache} register={register} title={title}".format(**row))
    if args.action == "solo" and not args.variant:
        row.update(allowed=granted, tick=now, expires=30, owner=KEY[0], ticket=KEY[1])
        file.write_text(json.dumps(dict(source="solo-06", rows=[row])) + "\n")


if __name__ == "__main__":
    main()
