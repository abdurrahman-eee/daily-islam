"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, basmala, has_heading, letters, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    text = scripture(edition)
    phrase = basmala(edition)
    headings = [c for c in text if has_heading(edition, c)]
    numbered = []
    for c, verses in text.items():
        for v in verses:
            words = tokens(verse_body(edition, c, v))
            if any(tuple(words[i:i + len(phrase)]) == phrase for i in range(len(words) - len(phrase) + 1)):
                numbered.append(f"{c}:{v}")
    verse_count = sum(map(len, text.values()))
    audit.measure(f"{edition}: chapter count", len(text), 114)
    audit.measure(f"{edition}: base letters in 1:1", len(letters(text[1][1])), 19)
    audit.measure(f"{edition}: unnumbered Basmala headings", len(headings), 112)
    audit.measure(f"{edition}: numbered Basmala locations", ", ".join(numbered), "1:1, 27:30")
    audit.measure(f"{edition}: Basmala occurrences including headings", len(headings) + len(numbered), 114)
    audit.measure(f"{edition}: chapters after chapter 1 omitting a heading",
                  ", ".join(str(c) for c in text if c != 1 and c not in headings), "9")
    audit.measure(f"{edition}: numbered verses", verse_count, 6236)
    audit.measure(f"{edition}: numbered verses plus unnumbered headings",
                  verse_count + len(headings), 6346)
    audit.measure(f"{edition}: after also excluding 9:128 and 9:129",
                  verse_count - sum(v in text[9] for v in (128, 129)) + len(headings), 6346)
audit.measure("Number of chapter IDs from 9 to 27 inclusive", len(range(9, 28)), 19)
audit.measure("Sum of chapter IDs from 9 to 27 inclusive", sum(range(9, 28)), 342)
audit.save()
