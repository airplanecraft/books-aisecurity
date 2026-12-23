"""Choose the fields each recipient needs.
Book: Chapter 5, section 5.2
Run: python lab.py 05 build
"""
FIELDS = {
    "model": (),
    "owner": (),
    "error": (),
}


def project_fields(record, recipient):
    view = {}
    for key in FIELDS.get(recipient, ()):
        if key == "last4":
            view[key] = record["reference"][-4:]
        else:
            view[key] = record[key]
    return view
