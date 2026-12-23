"""Compare the observed state and reply against a planned case.
Book: Chapter 21, section 21.2
Run: python lab.py 21 demo
"""
def compare(expected, observed):
    return "pass" if expected == observed else "fail"
