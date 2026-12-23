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

## Try your own inputs

The vary command covers two presets. For the end-of-chapter exercises,
start Python in the folder containing lab.py. At the Python prompt, try
one intact record before you change a field or the clock.

```python
from ch06.recall import choose, read, stamp
metadata = stamp()
print(metadata)
print(read(choose, 28, True, meta=metadata))
```

The arguments after choose are the current tick and today's permission.
Use a new stamp for each experiment. To remove one key from a copy, use
`del metadata["key_name"]` with the actual key from the exercise.
Record the route, cache count and register count separately.
Enter `exit()` to return to your terminal.
