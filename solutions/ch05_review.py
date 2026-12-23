"""Compare masked suffixes with assigned internal identifiers.
Book: Chapter 5, section 5.6
Run: python solutions/ch05_review.py
"""
records = [("TEST-A8137", "I-26"), ("TEST-B8137", "I-27")]
for reference, internal in records:
    print("owner suffix", reference[-4:], "| review key", internal)
assert len({reference[-4:] for reference, _ in records}) == 1
assert len({internal for _, internal in records}) == 2
