"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, letters, scripture, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    data = scripture(edition)
    audit.measure(f"{edition}: verses in Ash-Shams", len(data[91]), 15)
    for unify in (False, True):
        mode = "folding alif variants" if unify else "keeping alif variants"
        endings = {c: sum(letters(verse_body(edition, c, v), unify_alif=unify).endswith("ها")
                          for v in verses) for c, verses in data.items()}
        audit.measure(f"{edition}, {mode}: Ash-Shams verses ending in ها", endings[91], 15)
        matching = [c for c, verses in data.items() if len(verses) >= 10 and endings[c] == len(verses)]
        audit.measure(f"{edition}, {mode}: chapters of ten or more verses with uniform ها endings",
                      ", ".join(map(str, matching)) or "none", "91")
audit.save()
