"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import Counter
from decimal import Decimal
from fractions import Fraction
from math import isqrt

from quran import Audit, EDITIONS, scripture

audit = Audit(__file__)
for edition in EDITIONS:
    values = [chapter + len(verses) for chapter, verses in scripture(edition).items()]
    frequency = Counter(values)
    repeated = [n for n in values if frequency[n] > 1]
    unique = [n for n in values if frequency[n] == 1]
    audit.measure(f"{edition}: chapters with repeated sums", len(repeated), 74)
    audit.measure(f"{edition}: chapters with unique sums", len(unique), 40)
    audit.measure(f"{edition}: repeated-group sum", sum(repeated), 7906)
    audit.measure(f"{edition}: unique-group sum", sum(unique), 4885)
    ratio = Fraction(sum(repeated), sum(unique))
    numeric = Decimal(ratio.numerator) / Decimal(ratio.denominator)
    phi = (Decimal(1) + Decimal(5).sqrt()) / Decimal(2)
    audit.measure(f"{edition}: exact ratio", str(ratio), "7906/4885")
    audit.measure(f"{edition}: numerical ratio", f"{numeric:.9f}")
    audit.measure(f"{edition}: absolute difference from the golden ratio", f"{abs(numeric - phi):.9f}")
    total = sum(values)
    audit.measure(f"{edition}: total is prime", all(total % d for d in range(2, isqrt(total) + 1)), True)
audit.save()
