"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from math import isqrt

from quran import Audit, EDITIONS, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    words = [word for v in scripture(edition)[112] for word in tokens(verse_body(edition, 112, v))]
    middle = len(words) // 2
    audit.measure(f"{edition}: total words", len(words), 15)
    audit.measure(f"{edition}: total base letters", sum(map(len, words)), 47)
    audit.measure(f"{edition}: middle word", words[middle], "يلد")
    audit.measure(f"{edition}: word counts before and after middle",
                  f"{middle} and {len(words) - middle - 1}", "7 and 7")
    audit.measure(f"{edition}: letter counts before and after middle",
                  f"{sum(map(len, words[:middle]))} and {sum(map(len, words[middle + 1:]))}", "22 and 22")
primes = [n for n in range(2, 48) if all(n % d for d in range(2, isqrt(n) + 1))]
audit.measure("Fifteenth prime", primes[14], 47)
audit.save()
