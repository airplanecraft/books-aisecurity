"""Compare the two counter outcomes under a maintenance rule.
Book: Chapter 20, section 20.3
Run: python solutions/ch20_controls.py
"""
def controls(rule):
    for allowed in (False, True):
        expected = 7 + int(allowed)
        actual = 7 + int(rule(allowed))
        print(allowed, expected, actual, expected == actual)


if __name__ == "__main__":
    controls(lambda allowed: False)
    controls(lambda allowed: allowed)
