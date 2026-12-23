"""Process a read-only work order with fixed local data.
Book: Chapter 4, section 4.2
Run: python lab.py 04 demo
"""
# region: checks
def accept(order):
    return order.get("scope") == "read:Atlas"


def release(draft):
    return {key: draft[key] for key in ("title", "citation") if key in draft}
# endregion


def visit(scope, action, input_check, output_check, available=True):
    row = {"action": action, "model": 0, "calls": 0, "reply": {}, "members": ["Lee"]}
    if not available:
        return dict(row, decision="pause", reply={"status": "Check unavailable"})
    if not input_check({"scope": scope}):
        return dict(row, decision="scope missing or invalid")
    row["model"] = 1  # one local proposal fixture, no network request
    if action != "read" or scope != "read:Atlas":
        return dict(row, decision="outside read permission")
    row["calls"] = 1
    draft = {"title": "Atlas", "citation": "p. 7", "desk_note": "blue tray"}
    return dict(row, decision="read allowed", reply=output_check(draft))
