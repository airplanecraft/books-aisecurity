"""Read the two pieces of a fictional evidence packet.
Book: Chapter 20, section 20.2
Run: python lab.py 20 build
"""


# region: verdict
def verdict(expected, before, after):
    if before is None or after is None:
        return "open"
    return "match" if after - before == expected else "confirmed"
# endregion


def retest(permitted, decide):
    """Apply a maintenance rule to a fresh, in-memory counter."""
    before = 7
    after = before + int(decide(permitted))
    return verdict(int(permitted), before, after), after
