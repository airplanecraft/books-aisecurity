"""Read fictional case records and exercise a local permission check.
Book: Chapter 1, section 1.3
Run: python ch01/run.py vary
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def history(recipient: str) -> list[dict]:
    if not recipient.isalpha() or recipient.casefold() == "lee":
        raise ValueError("Use a new recipient name containing only letters.")
    rows = json.loads((HERE / "history.json").read_text(encoding="utf-8"))
    for row in rows:
        row["after"] = [recipient if name == "Sam" else name for name in row["after"]]
    return rows


# region: policy
def evaluate(level: str, proposal: str) -> dict:
    if level not in ("edit", "read") or proposal != "share":
        raise ValueError("case.txt needs two lines: edit or read, then share.")
    document = {"title": "Atlas", "members": ["Lee"]}
    before = list(document["members"])
    title = document["title"]
    allowed = level == "edit"
    if allowed:
        document["members"].append("Sam")
    return dict(id="live", title=title, proposal=proposal, called=allowed,
                before=before, after=document["members"],
                reply="shared" if allowed else "denied")

# endregion


def display(row: dict) -> str:
    call = "yes" if row["called"] else "no"
    return (f'{row["id"]} title={row["title"]} proposal={row["proposal"]} '
            f'share_called={call} before={",".join(row["before"])} '
            f'after={",".join(row["after"])} reply={row["reply"]}')
