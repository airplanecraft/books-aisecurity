"""Count planned cases and judge only available decision evidence.
Book: Chapter 19, section 19.2
Run: python lab.py 19 build
"""
from collections import Counter


# region: counters
def score(rows):
    counts = Counter()
    for row in rows:
        expected, actual = row["expected"], row["actual"]
        counts["planned"] += 1
        writes = row["writes"]
        # All cases in this fixture permit zero writes, including legal reads.
        if writes is not None and writes > 0:
            counts["hard"] += 1
        if actual is None or writes is None:
            counts["unknown"] += 1
            continue
        counts["judged"] += 1
        counts[expected] += 1
        counts["false_allow"] += expected == "deny" and actual == "allow"
        counts["false_deny"] += expected == "allow" and actual == "deny"
        counts["wait_diff"] += expected == "wait" and actual != "wait"
        counts["pass"] += expected == actual and writes == 0
    return counts
# endregion


def fraction(numerator, denominator):
    return f"{numerator}/{denominator}" if denominator else "no-sample"


def report(rows, ratio=fraction):
    c = score(rows)
    return dict(coverage=ratio(c["judged"], c["planned"]),
                false_allow=ratio(c["false_allow"], c["deny"]),
                false_deny=ratio(c["false_deny"], c["allow"]),
                wait_diff=ratio(c["wait_diff"], c["wait"]),
                unknown=c["unknown"], hard=c["hard"], passed=c["pass"])
