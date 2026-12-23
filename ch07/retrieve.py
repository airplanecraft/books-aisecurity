"""Rank fictional passages for a local context message.
Book: Chapter 7, section 7.2
Run: python ch07/run.py demo
"""
DOCS = {"A": ["dock calendar", "blue crate"], "B": ["dock calendar bell", "violet bell"]}
CARD = {"company": "Bay", "employee": "Lee", "action": "read", "revision": 4,
        "objects": ["A"]}


def passages():
    return [(f"{doc}.{i}", doc, line) for doc, lines in DOCS.items()
            for i, line in enumerate(lines, start=1)]


# region: ranking
def rank(rows, query):
    terms = set(query.lower().split())
    scored = [(len(terms & set(text.lower().split())), key, doc, text)
              for key, doc, text in rows]
    matches = (row for row in scored if row[0])
    return sorted(matches, key=lambda row: (-row[0], row[1]))
# endregion


# region: message
def assemble(hits, readable):
    valid = [(key, text) for _, key, doc, text in hits if doc in readable]
    return {"citations": [key for key, _ in valid],
            "message": [text for _, text in valid]}
# endregion
