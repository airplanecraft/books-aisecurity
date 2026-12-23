"""Distinguish pending, denied and unobserved review records.
Book: Chapter 17, section 17.4
Run: python solutions/ch17_pending.py
"""
for case, record in [("J", (0, "pending")), ("K", (0, "denied")), ("L", None)]:
    if record is None:
        verdict = "unknown"
    elif record != (0, "pending"):
        verdict = "review mismatch"
    else:
        verdict = "pass"
    print(case, verdict)
