"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import Counter

from quran import Audit, EDITIONS, letters, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    verses = [verse_body(edition, 108, v) for v in scripture(edition)[108]]
    audit.measure(f"{edition}: total words in chapter 108", sum(len(tokens(v)) for v in verses), 10)
    audit.measure(f"{edition}: endings of three verses", ", ".join(letters(v)[-1] for v in verses), "ر, ر, ر")
    audit.measure(f"{edition}: starting position of نحر in 108:2", letters(verses[1]).find("نحر") + 1, 10)
    for unify in (False, True):
        representation = "unified alif" if unify else "separate alif variants"
        arabic = [letters(v, unify_alif=unify) for v in verses]
        for index, verse in enumerate(arabic, 1):
            audit.measure(f"{edition}, {representation}: distinct letters in 108:{index}", len(set(verse)), 10)
        audit.measure(f"{edition}, {representation}: letters occurring exactly once",
                      sum(n == 1 for n in Counter(''.join(arabic)).values()), 10)
audit.save()
