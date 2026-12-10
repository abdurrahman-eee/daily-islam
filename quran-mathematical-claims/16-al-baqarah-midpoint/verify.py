"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import Counter

from quran import Audit, EDITIONS, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    size = len(scripture(edition)[2])
    audit.measure(f"{edition}: number of verses", size, 286)
    audit.measure(f"{edition}: midpoint boundary between verse numbers", f"{size // 2} and {size // 2 + 1}", "143 and 144")
    audit.measure(f"{edition}: side sizes after omitting 143", f"142 and {size - 143}", "142 and 143")
    for mode in ("written", "letters"):
        def frequencies(indices):
            return Counter(token for v in indices for token in tokens(verse_body(edition, 2, v), mode=mode))

        after = frequencies(range(144, size + 1))
        for end, label in ((142, "omitting verse 143"), (143, "splitting into two equal halves")):
            first = frequencies(range(1, end + 1))
            balanced = sum(first[word] == after[word] for word in first.keys() & after.keys())
            audit.measure(f"{edition}, {mode}: equal-frequency types, {label}", balanced,
                          143 if end == 142 else None)
audit.save()
