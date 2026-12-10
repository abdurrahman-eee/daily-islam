"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from datetime import date, timedelta

from quran import Audit, EDITIONS, ordinals

audit = Audit(__file__)
for edition in EDITIONS:
    order = ordinals(edition)
    target = order[54, 1]
    audit.measure(f"{edition}: ordinal of 54:1", target, 4847)
    audit.measure(f"{edition}: verses strictly after 54:1", len(order) - target, 1389)
    audit.measure(f"{edition}: verses from 54:1 inclusive", len(order) - target + 1)
epoch = date(622, 7, 19)
landing = date(1969, 7, 20)
def start(year):
    return epoch + timedelta(days=354 * (year - 1) + (3 + 11 * year) // 30)
year = max(y for y in range(1, 1501) if start(y) <= landing)
audit.measure("Civil tabular Hijri year on landing date", year, 1389)
audit.measure("Civil tabular calendar begins this Hijri year", start(year).isoformat())
audit.save()
