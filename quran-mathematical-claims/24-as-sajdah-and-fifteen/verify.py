"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, abjad, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    verses = scripture(edition)[32]
    values = {v: abjad(verse_body(edition, 32, v)) for v in verses}
    audit.measure(f"{edition}: numbered verses", len(verses), 30)
    audit.measure(f"{edition}: verse containing سُجَّدًا",
                  ", ".join(str(v) for v in verses if "سجدا" in tokens(verse_body(edition, 32, v))), "15")
    audit.measure(f"{edition}: Abjad value of 32:15", values[15], 5175)
    audit.measure(f"{edition}: Abjad value of 32:16", values[16], 4050)
    audit.measure(f"{edition}: verse numbers with Abjad values divisible by 15",
                  ", ".join(str(v) for v, value in values.items() if value % 15 == 0), "15, 16")
audit.save()
