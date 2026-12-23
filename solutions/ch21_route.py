"""Decide a release when one expected entry is absent.
Book: Chapter 21, section 21.3
Run: python solutions/ch21_route.py
"""
def judge(planned, found):
    return {key: found.get(key, "unjudged") for key in planned}


if __name__ == "__main__":
    result = judge(["desk", "queue", "form"], {"desk": "pass", "form": "pass"})
    print(result, "ship" if all(v == "pass" for v in result.values()) else "hold")
