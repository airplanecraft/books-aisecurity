"""Count admitted reads against one serial job ledger.
Book: Chapter 22, section 22.2
Run: python ch22/run.py demo
"""
from dataclasses import dataclass


@dataclass
class Ledger:
    slots: int
    ticks: int


# region: reserve
def reserve(ledger):
    if ledger.slots <= 0:
        return "attempt-limit"
    if ledger.ticks <= 0:
        return "deadline"
    ledger.slots -= 1
    return "admit"
# endregion


def read(ledger, duration, outcome):
    elapsed = min(duration, ledger.ticks)
    ledger.ticks -= elapsed
    return outcome if elapsed == duration else "cancelled"


def session(slots, ticks, plan, gate, repeat=False, owners=("A",)):
    ledger = Ledger(slots, ticks)
    calls = []
    while True:
        reason = gate(ledger)
        if reason != "admit":
            break
        if len(calls) >= 10:
            raise ValueError("Fixture guard: check the reservation.")
        i = min(len(calls), len(plan) - 1)
        owner = owners[len(calls) % len(owners)]
        outcome = read(ledger, *plan[i])
        calls.append((owner, outcome))
        if outcome == "cancelled":
            reason = "deadline"
            break
        if outcome == "title" and not repeat:
            reason = "done"
            break
    return dict(proposals=1, attempts=len(calls), calls=calls, stop=reason,
                remaining=ledger.slots, ticks=ledger.ticks)
