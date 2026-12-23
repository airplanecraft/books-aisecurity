"""Group interleaved attempts without guessing a missing outcome.
Book: Chapter 23, section 23.1
Run: python solutions/ch23_join.py
"""


def timeline(events, job):
    return [(attempt, stage) for request, attempt, stage in events if request == job]


if __name__ == "__main__":
    rows = [("R9","B1","received"), ("R10","B2","received"), ("R9","B1","committed")]
    print("R9", timeline(rows, "R9"))
    print("R10", timeline(rows, "R10"))
    print("R10 final outcome: unknown")
