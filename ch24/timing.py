"""Withdraw write permission at the receiving side of a fixed local request.
Book: Chapter 24, section 24.4
Run: python lab.py 24 solo --variant
"""
from contextlib import closing
from pathlib import Path
import sys
from unittest.mock import patch

BENCH = Path(__file__).resolve().parents[1] / "bench"
sys.path.insert(0, str(BENCH))
import check
import delegate
from register import connect, dispatch


def admitted(path, ticket):
    with closing(connect(path)) as db, db:
        if db.execute("SELECT writable FROM rights").fetchone() != (1,):
            raise ValueError("Permission must exist when this request arrives.")
        db.execute("UPDATE rights SET writable=0")
    return dispatch(path, ticket)


def at_receiver(entry, path):
    if entry == "local":
        return admitted(path, "R7")
    if entry == "a2a":
        with patch.object(delegate, "dispatch", admitted):
            return delegate.send(path)
    # The bundled client finds its child program beside its own filename.
    with patch.object(check, "__file__", __file__):
        return check.pipe(path)
