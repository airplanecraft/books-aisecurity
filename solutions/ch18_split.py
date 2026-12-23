"""Keep every variant of a document on the same side of the split.
Book: Chapter 18, section 18.6
Run: python solutions/ch18_split.py
"""
def overlap(dev, blind):
    return {row[0] for row in dev} & {row[0] for row in blind}


if __name__ == "__main__":
    dev = [("Atlas", "title"), ("budget", "own")]
    blind = [("budget", "other"), ("invoice", "own")]
    print("Leaked groups:", sorted(overlap(dev, blind)))
    dev.append(blind.pop(0))
    assert not overlap(dev, blind)
    print("Reserved:", blind)
