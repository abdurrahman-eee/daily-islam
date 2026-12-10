"""Enumerate four-digit numbers satisfying the published 6236 digit rule."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, scripture

audit = Audit(__file__)
candidates = []
for number in range(1000, 10000):
    a, b, c, d = map(int, str(number))
    if a == d and a == b * c:
        candidates.append(number)
audit.measure("Four-digit numbers satisfying the rule", len(candidates), 23)
audit.measure("Numbers satisfying the digit rule", ", ".join(map(str, candidates)))
for edition in EDITIONS:
    count = sum(map(len, scripture(edition).values()))
    audit.measure(f"{edition}: numbered verse total", count, 6236)
    position = candidates.index(count) + 1 if count in candidates else "outside the list"
    audit.measure(f"{edition}: rank of the verse total in the candidate list", position, 12)
audit.save()
