"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, letters, scripture, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    data = scripture(edition)
    refs = [(c, v, i) for c, verses in data.items() for v in verses
            for i, letter in enumerate(letters(verse_body(edition, c, v)), 1) if letter == "ط"]
    mid = len(refs) // 2
    audit.measure(f"{edition}: ṭāʾ tokens across numbered verses", len(refs), 1273)
    audit.measure(f"{edition}: middle position", mid + 1, 637)
    audit.measure(f"{edition}: middle chapter, verse and letter",
                  ":".join(map(str, refs[mid])), "20:1:1")
    audit.measure(f"{edition}: number on either side", f"{mid} and {len(refs) - mid - 1}", "636 and 636")
    audit.measure(f"{edition}: ṭāʾ letters in chapter 20", sum(c == 20 for c, _, _ in refs), 28)
audit.words("Chapter openings with tagged ṭāʾ initials",
            (row for row in find(tags=("INL",)) if row.verse == 1 and row.form.startswith("T")), 4)
audit.save()
