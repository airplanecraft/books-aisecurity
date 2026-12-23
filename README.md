# AI Agent Security Engineering

Source: https://github.com/airplanecraft/books-aisecurity.git

Extract the complete ZIP into a new writable directory.
Use CPython 3.12 with its standard library. No internet access after download, cloud accounts,
model keys or extra packages are needed. Work in the folder containing lab.py.
Examples below use python3.12. On Windows use py -3.12.

    python3.12 lab.py check
    python3.12 lab.py 01 start
    python3.12 lab.py 01 demo
    python3.12 lab.py 01 inspect

Follow the chapter exercises before running solo. Each successful run saves
printed evidence in work/NN/runs/001/result.txt and subsequent numbered folders.
Inspect an earlier run with inspect --run 001. Inspect reads the saved text.
To verify a claim, also read the underlying data identified in each chapter.
Use fresh instead of start to preserve an old exercise folder and start over.

    python3.12 lab.py 02 start --from 01
    python3.12 lab.py 03 start --from 02

Omit --from for an independent example. The manifest detects accidental
changes to the prior observation. It does not authenticate the author.
All cases are fictional. Chapter 3 runs a fixed sequence. No live model
recording is included in this edition. The replay command stops explicitly.
Edit only the exercise files you trust. They are local Python, not sandboxed.

Code distributed under the MIT License. See LICENSE.

## Reading routes

| Chapters | What to check |
| --- | --- |
| 01–03 | Compare the reply, the call history and the final member list. |
| 04–07 | Decide which fields and documents can reach each recipient. |
| 08–12 | Validate the request, the permission and the change at the point of execution. |
| 13–16 | Compare the sender, the receiver and the underlying records. |
| 17–21 | Write expected outcomes and decide whether a release is ready. |
| 22–24 | Limit work, reconstruct an incident and repeat the final checks. |

Start a chapter with its two-digit number and the supplied record. For example:

    python3.12 lab.py 04 start
    python3.12 lab.py 04 demo
    python3.12 lab.py 04 inspect --run 001

Read the exercise before editing work/04/task.py. The starter intentionally
does not pass every check. Use build after editing, vary for the comparison
and solo after writing your prediction. Chapter 1 uses a simpler sequence.
The chapter READMEs identify the files used in each listing.

A fresh exercise uses the chapter's example. With --from, the launcher
copies evidence from the previous exercise. It does not carry over live
permissions or databases. Some chapters start a local child process or bind
to a loopback address for the duration of the exercise. No remote service
or billable key is required. Use a directory where you can write files.

## Tests and local submissions

Run the included checks from the folder that contains lab.py:

    python3.12 -B -m unittest discover -s tests -v

The transfer exercise in chapters 21, 23 and 24 is for your own trusted
copies. The receiving program checks filenames, edition and recorded file
digests before accepting your work. Review the Python source before running
a retest. Never run a submission you do not trust. Keep your own files under
work/ and incoming/ out of version control. See ERRATA.md for issue reports.

## Comparing the three entrances

The later exercises use the included [three-entrance bench](bench/README.md).
Run `python3.12 bench/check.py approved` to compare a repeated request
against the independent member list, revision and receipt counts. The adapters
use the standard library and a fixed local protocol subset. The test suite
needs permission to bind loopback sockets and start local Python children.

For chapters 14, 17 and 18, use bridge-cut to start the optional interrupted
reply exercise. Reuse the printed scene number with bridge-retry --run.
Use bridge-before to compare the case without a commit. bridge-paths displays
a fixed decision table. See the chapter for the separate live transport runs.

For chapters 21, 23 and 24, finish solo first. Export creates submission.zip
in the chapter work folder. Transfer it into incoming/ in a separate clean
copy, run import there and review the files before retest. The supplied
examples use fictional data. Do not put any private information into them.

## Command index

Each chapter folder has a commands.md file, for example
[Chapter 1](ch01/commands.md). Use the section numbers to find the command
you want to copy. Read the steps between commands in the book. Some blocks
are alternatives, some need a prediction or a change to a working file,
and some deliberately exercise a failure. Do not run an index as a script.

## What travels with your submission

A successful solo saves a snapshot of the exercise modules, tests and
selected fictional case definitions in work/NN/portfolio.json. A start
with --from copies that file and the observation. A standalone start
begins a new history. Look at the saved sources before exporting.
Keep secrets and real data out of exercise files. The ZIP includes
the portfolio but leaves databases, sessions and receipts on the sender.
Import restores text only. The optional chapter 24 comparison executes
your own saved chapter 21 functions. Use only your own trusted copies.
