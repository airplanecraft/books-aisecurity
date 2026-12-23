"""Compare an unavailable check with a permitted document read.
Book: Chapter 4, section 4.1
Run: python solutions/ch04_counts.py
"""
def classify(available, count):
    if not available:
        return "pause confirmed" if count == 0 else "investigate"
    return "read confirmed" if count == 1 else "investigate"


if __name__ == "__main__":
    for evidence in ((False, 0), (True, 1), (False, 1)):
        print(*evidence, classify(*evidence))
