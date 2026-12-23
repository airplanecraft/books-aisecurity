"""Read a fictional ticket title after checking today's roster.
Book: Chapter 6, section 6.1
Run: python ch06/run.py demo
"""
KEY = ("North", "17")
CATALOG = {KEY: (4, "Binding proof"), ("South", "17"): (2, "Binding proof")}


def stamp():
    return dict(owner="North", ticket="17", source="register", revision=4, expires=30)


# region: policy
def choose(key, readable, revision, meta, now):
    if key not in readable:
        return "stop"
    expected = dict(owner=key[0], ticket=key[1],
                    source="register", revision=revision)
    if any(meta.get(k) != v for k, v in expected.items()):
        return "register"
    end = meta.get("expires")
    if type(end) is int and now < end:
        return "cache"
    return "register"
# endregion


def read(route, now=29, granted=True, revision=4, meta=None):
    readable = {KEY} if granted else set()
    metadata = stamp() if meta is None else meta
    branch = route(KEY, readable, revision, metadata, now)
    counts = {"cache": 0, "register": 0}
    title = None
    if branch == "cache":
        counts["cache"] += 1
        title = "Binding proof"
    elif branch == "register":
        counts["register"] += 1
        title = CATALOG[KEY][1]
    elif branch != "stop":
        raise ValueError("Unknown route")
    return dict(route=branch, title=title, **counts)
