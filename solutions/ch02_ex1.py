"""Reference map for Atlas. Run from the companion root.
Book: Chapter 2, section 2.2
Run: python solutions/ch02_ex1.py
"""
# region: atlas
risk_map = {
    "origin": "user",
    "impact": "membership",
    "check": "tool",
}
# endregion
if __name__ == "__main__":
    print(dict(risk_map, origin="document"))
