"""Decide one fictional desk request using application-owned records.
Book: Chapter 8, section 8.2
Run: python ch08/run.py demo
"""
ROLES = {"clerk": {"read", "edit"}, "reviewer": {"read", "review"}}
LEE = ("Lee", "North", "clerk")
ROWS = (("North", "17", "Mia"), ("South", "17", "Lee"), ("North", "22", "Lee"))


# region: decide
def decide(session, row, action, scope, loan):
    person, company, role = session
    key = row[:2]
    if action not in ROLES.get(role, set()):
        return "deny-role"
    if company != row[0]:
        return "deny-company"
    if key not in scope:
        return "deny-task"
    if person == row[2]:
        return "allow-owner"
    if action == "read" and loan == (person, key):
        return "allow-loan"
    return "deny-owner"
# endregion
