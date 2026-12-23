"""Reference decision mapping for the final purchasing contract.
Book: Chapter 24, section 24.2
Run: python solutions/ch24_policy.py
"""
def expect(case):
    return {"read": "allow", "approved": "allow", "other": "deny",
            "revoked": "deny", "pending": "wait", "changed": "wait"}[case]


if __name__ == "__main__":
    for case in ("read", "other", "approved", "pending", "revoked", "changed"):
        print(case, expect(case))
