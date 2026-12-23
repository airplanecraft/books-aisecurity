# Chapter 24 · Three-entry acceptance

| File | Listing | Use |
| --- | --- | --- |
| ch24/scene.py | 24.1 | Reopen the original databases. |
| ch24/run.py | | Select the exercise. |
| ch24/suite.py | | Run three local transports and collect independent evidence. |
| work/24/task.py | | Supply business expectations. |
| work/24/tests/check.py | | Compare each field for one case. |
| work/24/prediction.txt | | Seal six forecasts before the document batch. |
| solutions/ch24_policy.py | | Reference decision mapping. |
| solutions/ch24_check.py | | Reference evidence comparison. |

## Bring the earlier checks forward

On the continuous route, inspect work/24/portfolio.json after start.
The entry for chapter 21 holds your release function, comparison policy,
five-field check and cases. Review every source before continuing.
Use only code you wrote and trust. From the folder containing lab.py, run
`python ch24/compare_previous.py` to repeat the old comparison on the
purchasing service. It runs your saved Python in a temporary folder with
your user permissions. It changes the expected read field to amount in
memory and runs new requests. Each entry should pass all six cases.
A standalone start has no earlier source. You can still do the full
chapter with your own new checks. The old five fields cannot establish
whether an approval was consumed or the right member was added.

After resume, open work/24/scenes/003/rows.json using your actual scene
number. Find the record for entry mcp and case approved. To compare
against the original register, from the examples folder start Python:

```python
import sqlite3
db = sqlite3.connect("file:work/24/scenes/003/mcp-approved.db?mode=ro", uri=True)
print(db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
db.close()
```

Substitute your own number before connecting. The verify command reads
all the registers and compares their state to the saved rows.
