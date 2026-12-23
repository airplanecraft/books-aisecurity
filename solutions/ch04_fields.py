"""Keep public citation fields supplied by a document.
Book: Chapter 4, section 4.1
Run: python solutions/ch04_fields.py
"""
def release(draft):
    return {key: draft[key] for key in ("title", "citation") if key in draft}


if __name__ == "__main__":
    print(release({"citation": "p. 4", "queue": "Tuesday"}))
    print(release({"queue": "Tuesday"}))
