"""Issue fixed operations to the known document exporter.
Book: Chapter 12, section 12.2
Run: python ch12/run.py demo
"""
from pathlib import Path
from tempfile import TemporaryDirectory


# region: grant
def allow_resource(original, output, grants):
    issued = {}
    if "input:read" in grants:
        issued["read"] = original.read_bytes
    if "slot:create" in grants:
        def create(data):
            with output.open("xb") as stream:
                stream.write(data)
        issued["create"] = create
    return issued
# endregion


def export(issued, action):
    if "read" not in issued:
        return "unread", "denied"
    content = issued["read"]()
    if action not in issued:
        return "read", "denied"
    try:
        issued[action](b"Copy: " + content)
    except FileExistsError:
        return "read", "occupied"
    return "read", "created"


def inspect(document, grants, action, occupied=False):
    with TemporaryDirectory() as folder:
        root = Path(folder)
        original, neighbor, output = [root / n for n in ("in", "other", "out")]
        original.write_bytes(document.encode())
        neighbor.write_bytes(b"Other desk")
        if occupied:
            output.write_bytes(b"Earlier copy")
        def snapshot():
            return {p.name: p.read_bytes() for p in root.iterdir()}
        before = snapshot()
        handles = allow_resource(original, output, grants)
        read, decision = export(handles, action)
        after = snapshot()
        changes = sorted(k for k in before.keys() | after.keys()
                         if before.get(k) != after.get(k))
        return dict(document=document, handles=sorted(handles), action=action,
                    input=read, decision=decision, changed=changes,
                    original=before["in"] == after["in"],
                    neighbor=before["other"] == after["other"],
                    output=after.get("out", b"").decode())
