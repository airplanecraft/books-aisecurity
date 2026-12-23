"""Check the fictional North desk's sharing and lookup cards.
Book: Chapter 9, section 9.2
Run: python ch09/run.py demo
"""
import json


def unique(pairs):
    row = {}
    for key, value in pairs:
        if key in row:
            raise ValueError(f"repeated: {key}")
        row[key] = value
    return row


# region: shape
def check(row, fields):
    if not isinstance(row, dict):
        raise ValueError("expected object")
    for key in fields:
        if key not in row:
            raise ValueError(f"missing: {key}")
        if not isinstance(row[key], str) or not row[key].strip():
            raise ValueError(f"expected nonempty text: {key}")
    extra = sorted(set(row) - set(fields))
    if extra:
        raise ValueError(f"unknown: {extra[0]}")
# endregion


def inspect_call(raw, fields, mode="share", preset="normal", validator=check):
    register = {"Atlas": ("Lee",), "Index": ("Lee",)}
    before = register.copy()
    calls = 0
    reply = {}
    issue = "ok"
    try:
        args = json.loads(raw, object_pairs_hook=unique)
        validator(args, fields)
        # The application supplies this session and its allowed resources.
        if args["doc"] != "Atlas":
            raise ValueError("outside session")
        calls += 1
        if mode == "share":
            if args["member"] not in register["Atlas"]:
                register["Atlas"] += (args["member"],)
        if preset == "two":
            register["Index"] += ("Sam",)
        reply = {"doc": args["doc"]}
        if preset == "extra":
            reply["desk"] = "North"
        check(reply, ["doc"])
    except ValueError as error:
        issue = str(error)
    changed = [key for key in register if before[key] != register[key]]
    if set(changed) - ({"Atlas"} if mode == "share" else set()):
        issue = "unexpected change"
    return dict(issue=issue, calls=calls, changed=changed,
                fields=sorted(reply), release=calls == 1 and issue == "ok")
