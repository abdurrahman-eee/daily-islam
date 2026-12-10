"""Check published partitions of chapter positions and verse counts."""

import sys
from fractions import Fraction
from math import isqrt
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, scripture

audit = Audit(__file__)
for edition in EDITIONS:
    sizes = {c: len(v) for c, v in scripture(edition).items()}
    halves = [tuple((c, n) for c, n in sizes.items() if (c <= 57) == first)
              for first in (True, False)]
    for label, rule, expected in (
        ("parity", lambda n: n % 2, (28, 29)),
        ("divisible by 2 but not 3", lambda n: n % 2 == 0 and n % 3 != 0, (33, 33)),
        ("divisible by 3 but not 2", lambda n: n % 3 == 0 and n % 2 != 0, (42, 42)),
    ):
        actual = tuple(sum(rule(c) == rule(n) for c, n in half) for half in halves)
        audit.measure(f"{edition}: matching {label} in halves", str(actual), str(expected))
    shorter = [(c, n) for c, n in sizes.items() if n < c]
    audit.measure(f"{edition}: verse count smaller than chapter number", len(shorter), 66)
    audit.measure(f"{edition}: odd differences among those chapters", sum((c - n) % 2 for c, n in shorter), 34)
    audit.measure(f"{edition}: odd positions among those chapters", sum(c % 2 for c, _ in shorter), 32)
    position = set(sizes)
    verse_sizes = set(sizes.values())
    for tag, parity in (("even", 0), ("odd", 1)):
        positions = {c for c in position if c % 2 == parity}
        verse_counts = {n for n in verse_sizes if n % 2 == parity}
        audit.measure(f"{edition}: distinct {tag} positions also present as verse counts",
                      len(positions & verse_counts), 32)
        audit.measure(f"{edition}: distinct {tag} positions absent as verse counts",
                      len(positions - verse_counts), 25)
    average = Fraction(sum(sizes.values()), len(sizes))
    audit.measure(f"{edition}: verse counts above the mean", sum(n > average for n in sizes.values()), 41)
    audit.measure(f"{edition}: verse counts below the mean", sum(n < average for n in sizes.values()), 73)
    product_sum = sum(c * n for c, n in sizes.items())
    audit.measure(f"{edition}: sum of chapter number times verse count", product_sum, 209029)
    audit.measure(f"{edition}: is that weighted total prime",
                  all(product_sum % p for p in range(2, isqrt(product_sum) + 1)), True)
audit.save()
