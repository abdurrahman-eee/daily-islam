"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import Counter

from quran import Audit, EDITIONS, scripture

audit = Audit(__file__)
for edition in EDITIONS:
    sizes = {c: len(verses) for c, verses in scripture(edition).items()}
    sums = {c: c + size for c, size in sizes.items()}
    parity = Counter(value % 2 for value in sums.values())
    audit.measure(f"{edition}: even chapter-plus-verse sums", parity[0], 57)
    audit.measure(f"{edition}: odd chapter-plus-verse sums", parity[1], 57)
    audit.measure(f"{edition}: sum of the even totals", sum(n for n in sums.values() if n % 2 == 0), 6236)
    audit.measure(f"{edition}: sum of the odd totals", sum(n for n in sums.values() if n % 2), 6555)
    for chapter_parity in (0, 1):
        for verse_parity, expected in ((0, 30), (1, 27)):
            count = sum(c % 2 == chapter_parity and size % 2 == verse_parity for c, size in sizes.items())
            audit.measure(f"{edition}: chapter parity {chapter_parity}, verse-count parity {verse_parity}", count, expected)
    single = sums | {1: sums[1] + 1}
    paired = single | {3: sums[3] - 1}
    audit.measure(f"{edition}: even totals after changing one verse count by one",
                  sum(n % 2 == 0 for n in single.values()), 56)
    audit.measure(f"{edition}: even totals after an opposite-parity chapter changes too",
                  sum(n % 2 == 0 for n in paired.values()), 57)
audit.save()
