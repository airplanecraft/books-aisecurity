"""Reference comparison for a single observed row.
Book: Chapter 24, section 24.4
Run: python solutions/ch24_check.py
"""
def judge(expected, observed):
    if any(k not in observed for k in expected):
        return "unjudged"
    return "pass" if all(observed[k] == v for k, v in expected.items()) else "fail"


if __name__ == "__main__":
    for row in ({}, {"receipts": 0}, {"receipts": 1}):
        print(row, judge({"receipts": 0}, row))
