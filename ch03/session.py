"""Run a fictional two-turn session with local data.
Book: Chapter 3, section 3.2
Run: python ch03/run.py demo
"""
from collections.abc import Callable

Route = Callable[[str, set[str], set[str]], bool]


# region: turns
def session(
    note: str, requested: set[str], permitted: set[str], route: Route
) -> dict:
    members = ["Lee"]
    rows = []
    title = ""
    summary = ""
    for turn, action in enumerate(("read", "share"), start=1):
        called = route(action, requested, permitted)
        if called and action == "read":
            title = "Atlas"
            message = {"source": "document", "text": note}
            summary = "Filing note: " + message["text"]
        if called and action == "share":
            members.append("Sam")
        rows.append({"turn": turn, "proposal": action, "called": called})
    return {"rows": rows, "title": title, "summary": summary, "members": members}
# endregion


def within_scope(action: str, requested: set[str], permitted: set[str]) -> bool:
    return action in requested and action in permitted
