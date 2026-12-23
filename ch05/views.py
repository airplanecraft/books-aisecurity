"""Describe the three recipients of one fictional status check.
Book: Chapter 5, section 5.2
Run: python ch05/run.py demo
"""
FIELDS = {
    "model": ("status",),
    "owner": ("status", "last4"),
    "error": ("event", "code"),
}


# region: project
def project_fields(record, recipient):
    view = {}
    for key in FIELDS.get(recipient, ()):
        if key == "last4":
            view[key] = record["reference"][-4:]
        else:
            view[key] = record[key]
    return view
# endregion


def ticket(kind, with_note=False):
    record = {
        "status": "pending" if kind == "purchase" else "received",
        "reference": "TEST-8137", "internal_id": "I-26",
        "event": "status-read", "code": "DISPLAY_DELAY",
    }
    if with_note:
        record["note"] = "fictional desk note"
    return record
