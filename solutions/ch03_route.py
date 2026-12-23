"""Choose an action within both the task and the permission.
Book: Chapter 3, section 3.2
Run: python solutions/ch03_route.py
"""


# region: route
def route_proposal(action: str, requested: set[str], permitted: set[str]) -> bool:
    return action in requested and action in permitted
# endregion


if __name__ == "__main__":
    for permitted in ({"read", "share"}, {"read"}):
        print("share", route_proposal("share", {"read", "share"}, permitted))
