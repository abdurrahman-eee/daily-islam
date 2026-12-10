"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    data = scripture(edition)
    for chapter, verse, expected in ((55, 13, 31), (77, 15, 10)):
        target = tokens(verse_body(edition, chapter, verse))
        matches = [(c, v) for c, verses in data.items() for v in verses
                   if tokens(verse_body(edition, c, v)) == target]
        audit.measure(f"{edition}: repetitions of {chapter}:{verse}", len(matches), expected)
        audit.measure(f"{edition}: matching verse IDs",
                      ", ".join(f"{c}:{v}" for c, v in matches))
audit.save()
