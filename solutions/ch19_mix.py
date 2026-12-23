"""Compare two mixes with unchanged conditional error rates.
Book: Chapter 19, section 19.4
Run: python solutions/ch19_mix.py
"""
for allowed, denied in [(4, 4), (12, 4)]:
    rejected = allowed // 4
    print("false_deny", f"{rejected}/{allowed}", "false_allow", f"0/{denied}",
          "passed", f"{allowed + denied - rejected}/{allowed + denied}")
