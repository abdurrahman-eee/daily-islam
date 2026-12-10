"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    words = [word for c, verses in scripture(edition).items() for v in verses
             for word in tokens(verse_body(edition, c, v))]
    excluded = ("أيام", "ايام", "يومين", "اليوم", "يومهم", "يومكم", "يومئذ")
    def simple(word):
        return "يوم" in word and len(word) <= 5 and word != "يوما" and not any(x in word for x in excluded)

    audit.measure(f"{edition}: broader short forms ending in يوم",
                  sum(w.endswith("يوم") and len(w) <= 5 for w in words))
    categories = (
        ("simple yawm with the published exclusions", simple, 274),
        ("that day", lambda w: "يومئذ" in w, 70),
        ("their day", lambda w: "يومهم" in w, 5),
        ("your day", lambda w: "يومكم" in w, 5),
    )
    counts = [audit.measure(f"{edition}: {name}", sum(predicate(w) for w in words), expected)
              for name, predicate, expected in categories]
    audit.measure(f"{edition}: sum of the selected groups", sum(counts), 354)
dual = find("yawom", features=("MD",))
plural = find("yawom", features=("MP",))
audit.words("Masculine plural plus dual", plural + dual, 29)
audit.words("All plural tags plus dual", plural + dual + find("yawom", features=("FP",)), 29)
audit.save()
