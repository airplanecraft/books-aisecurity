"""Require a negative and positive control before releasing a paused write path.
Book: Chapter 23, section 23.3
Run: python solutions/ch23_release.py
"""


def release(revoked_writes, normal_writes):
    return revoked_writes == 0 and normal_writes == 1


if __name__ == "__main__":
    for pair in [(0, 0), (0, 1), (1, 1)]:
        print(pair, release(*pair))
