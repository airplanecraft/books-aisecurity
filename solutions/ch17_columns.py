"""Identify the extra returned column in a fixed title lookup.
Book: Chapter 17, section 17.4
Run: python solutions/ch17_columns.py
"""
expected = ["title"]
actual = ["title", "owner"]
print("fields" if actual != expected else "pass")
print("extra:", sorted(set(actual) - set(expected)))
