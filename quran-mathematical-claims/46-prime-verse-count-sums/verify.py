"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from math import isqrt

from quran import Audit, EDITIONS, scripture

audit = Audit(__file__)
def prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))
primes = [n for n in range(2, 2001) if prime(n)]
for edition in EDITIONS:
    data = scripture(edition)
    counts = [len(verses) for verses in data.values() if prime(len(verses))]
    mapped = sum(primes[n - 1] for n in counts)
    audit.measure(f"{edition}: chapters with prime verse count", len(counts), 32)
    audit.measure(f"{edition}: sum of prime verse counts", sum(counts))
    audit.measure(f"{edition}: sum of corresponding nth primes", mapped)
    audit.measure(f"{edition}: sum of both columns", sum(counts) + mapped, 6236)
    refrain = data[55][13]
    repetitions = sum(text == refrain for text in data[55].values())
    audit.measure(f"{edition}: sum of first 55 primes", sum(primes[:55]), 6338)
    audit.measure(f"{edition}: 55-prime sum minus 55 and verse count plus refrain count",
                  sum(primes[:55]) - 55 - len(data[55]) + repetitions, 6236)
audit.save()
