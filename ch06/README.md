# Remembered titles
From the repository root, run `python lab.py 06 start` and `python lab.py 06 demo`.
Edit the routing function in work/06/task.py, then run `python lab.py 06 build`.
Set work/06/clock.txt to before or edge and run `python lab.py 06 vary`.
For solo, save the predicted route and both read counts in work/06/prediction.txt
and run `python lab.py 06 solo`. Use work/06/variant.txt for the optional
`python lab.py 06 solo --variant`. Only regular solo writes the next observation.
Listing 6.1 in ch06/recall.py implements the permission and stamp checks.

| File | Listing | Reader action |
| --- | --- | --- |
| ch06/recall.py | 6.1 | Compare the first decision with the saved stamp. |
