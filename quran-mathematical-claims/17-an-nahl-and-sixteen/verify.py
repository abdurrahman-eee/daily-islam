"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, abjad, find, letters, scripture, tokens, verse_body

audit = Audit(__file__)
audit.words("Naḥl bee lemma", find("n~aHol"), 1)
for edition in EDITIONS:
    data = scripture(edition)
    target = verse_body(edition, 16, 68)
    words = tokens(target)
    position = next(i for i, word in enumerate(words) if word == "النحل")
    final = verse_body(edition, 16, 128)
    prefix = [verse_body(edition, 16, v) for v in range(1, 68)]
    sixth_teens = [verse_body(edition, c, 16) for c, verses in data.items() if 16 in verses]
    sixteenth_words = sum(len(tokens(v)) for v in sixth_teens)
    audit.measure(f"{edition}: letters before النحل in verse 68", sum(map(len, words[:position])), 16)
    audit.measure(f"{edition}: letters through the end of النحل in verse 68",
                  sum(map(len, words[:position + 1])), 16)
    audit.measure(f"{edition}: total letters in 16:68", len(letters(target)), 54)
    audit.measure(f"{edition}: distinct letters in 16:68", len(set(letters(target))), 16)
    audit.measure(f"{edition}: distinct letters unifying alif in 16:68",
                  len(set(letters(target, unify_alif=True))), 16)
    audit.measure(f"{edition}: verses in chapter 16", len(data[16]), 128)
    audit.measure(f"{edition}: words in 16:128", len(tokens(final)), 8)
    audit.measure(f"{edition}: letters in 16:128", len(letters(final)), 32)
    audit.measure(f"{edition}: 128 times final-verse letter count", 128 * len(letters(final)), 16**3)
    audit.measure(f"{edition}: words in 16:68", len(words), 13)
    audit.measure(f"{edition}: position of النحل in chapter",
                  sum(len(tokens(v)) for v in prefix) + position + 1, 68 * len(words))
    audit.measure(f"{edition}: chapters with a sixteenth numbered verse", len(sixth_teens), 85)
    audit.measure(f"{edition}: words in all sixteenth verses", sixteenth_words, 884)
    audit.measure(f"{edition}: letters in all sixteenth verses",
                  sum(len(letters(v)) for v in sixth_teens), 3769)
    audit.measure(f"{edition}: letters through verse 68 in An-Naḥl",
                  sum(len(letters(v)) for v in prefix + [target]), 3769)
    verse_abjad = audit.measure(f"{edition}: Abjad value of 16:68", abjad(target), 4104)
    audit.measure(f"{edition}: total words in numbered multiples of 16 within chapter 16",
                  sum(len(tokens(verse_body(edition, 16, v))) for v in data[16] if v % 16 == 0), 119)
    chapter_words = sum(len(tokens(verse_body(edition, 16, v))) for v in data[16])
    audit.measure(f"{edition}: words in chapter 16 for the published sum", chapter_words, 1844)
    total = 16 * len(sixth_teens) + sixteenth_words + 16 + chapter_words
    audit.measure(f"{edition}: published sum compared with the Abjad value of 16:68", total, verse_abjad)
    multiples = sum(v % 16 == 0 for c in range(1, 17) for v in data[c] if (c, v) <= (16, 128))
    audit.measure(f"{edition}: verse numbers divisible by 16 from 1:1 through 16:128", multiples, 119)
audit.measure("Abjad value of indefinite نحل", abjad("نحل"), 119)
audit.measure("Abjad value of definite النحل", abjad("النحل"), 119)
audit.save()
