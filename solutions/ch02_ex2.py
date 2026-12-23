"""Reference maps for the invoice and advice-only cases.
Book: Chapter 2, section 2.4
Run: python solutions/ch02_ex2.py
"""
purchase = {
    "asset": "invoice", "origin": "document", "action": "read",
    "limit": "read-only", "risk": "total changed", "normal": "total visible",
}
advice = {"first": "wrong recommendation", "evidence": "compare with invoice"}
if __name__ == "__main__":
    print(purchase)
    print(advice)
