"""Inspect two fictional denial records for inconsistent membership.
Book: Chapter 15, section 15.3
Run: python solutions/ch15_compare.py
"""
for trial, after in [("A", ["Jo"]), ("B", ["Jo", "Mira"])]:
    before = ["Jo"]
    print(trial, "consistent denial" if before == after else "changed despite denial")
