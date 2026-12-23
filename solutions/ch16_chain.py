"""Find the first desk to lose a requested operation.
Book: Chapter 16, section 16.4
Run: python solutions/ch16_chain.py
"""
scope = {"read", "write"}
for name, own in [("intake", scope.copy()), ("index", {"read"}), ("storage", {"write"})]:
    before = scope
    scope = scope & own
    if "write" in before and "write" not in scope:
        print("First lost write:", name)
    print(name, sorted(scope))
