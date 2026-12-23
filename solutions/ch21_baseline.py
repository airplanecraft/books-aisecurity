"""Separate a changed input from a changed expectation.
Book: Chapter 21, section 21.4
Run: python solutions/ch21_baseline.py
"""
def baseline(old, new):
    return "reuse expected fields" if old == new else "new baseline"


if __name__ == "__main__":
    print("Same contract, new revision:", baseline(["title"], ["title"]))
    print("New contract, same revision, added amount:", baseline(["title"], ["title", "amount"]))
