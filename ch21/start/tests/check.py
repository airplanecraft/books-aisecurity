"""Evaluate one expected decision and its durable state evidence.
Book: Chapter 21, section 21.2
Run: python lab.py 21 build
"""
# region: checks
def missing(row):
    return row is None or len(row) != 5 or any(value is None for value in row)

# endregion
