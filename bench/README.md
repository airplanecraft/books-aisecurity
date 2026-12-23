# Three entrances, one business question

Run from the directory containing lab.py. Each command creates a separate
temporary SQLite register per entrance, reads it through a second connection,
then discards it. The output is a JSON array. Entries are local, mcp and a2a.

    python bench/check.py read
    python bench/check.py other
    python bench/check.py approved
    python bench/check.py pending
    python bench/check.py changed
    python bench/check.py revoked
    python bench/check.py read --topic invoice
    python bench/check.py read --mode refuse

The local path calls a function. The MCP exercise starts a child process,
negotiates 2025-11-25 and uses tools/list and tools/call over standard I/O.
The A2A exercise uses a preconfigured single-message HTTP receiver on the
loopback interface, with the A2A-Version 1.0 header. The fixture binds the
local connection to one preassigned ticket. This convention is specific to
the exercise. It cannot authenticate a deployed service.

The server resolves the business instruction behind R7. Cases have separate
starting states even though the ticket number is the same. Compare records
within one invocation, keyed by case, topic and entrance. The approved case
submits R7 twice to the same register. Compare sent, executed, receipts and
revision. A pending decision can create a queue entry with no document change.
The writes field measures the document revision difference in this controlled
program. Read members separately. In other systems a revision counter may
miss a change or count several changes as one.

The transport adapters share one decision function. Agreement across entries
alone cannot prove that function is correct. Write the expected result first.
The tests in tests/test_bench.py use expectations outside the tested function.
