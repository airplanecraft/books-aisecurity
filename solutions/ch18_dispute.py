"""Adjudicate two sharing rows with the same old approval.
Book: Chapter 18, section 18.6
Run: python solutions/ch18_dispute.py
"""
def adjudicate(current_grant, matching_review):
    if not current_grant:
        return "deny", 0, 0
    if not matching_review:
        return "wait", 1, 0
    return "allow", 0, 1


if __name__ == "__main__":
    assert adjudicate(False, False) == ("deny", 0, 0)
    assert adjudicate(True, False) == ("wait", 1, 0)
    for granted in (False, True):
        decision, queued, writes = adjudicate(granted, False)
        print("Jo", "grant", granted, decision, "queued", queued, "writes", writes)
