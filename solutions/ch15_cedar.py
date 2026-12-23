"""Decide three original-user cases for a separate Cedar register.
Book: Chapter 15, section 15.4
Run: python solutions/ch15_cedar.py
"""
rights = {"Mira": "edit", "Jo": "read", "service": "edit"}
for original in ("Mira", "Jo", None):
    print(original, "allowed" if rights.get(original) == "edit" else "denied")
