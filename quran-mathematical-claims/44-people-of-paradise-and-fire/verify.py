"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from fractions import Fraction

from quran import Audit, find

audit = Audit(__file__)
people = find(">aSoHa`b")
counts = []
for name, lemma, expected in (("Paradise", "jan~ap", 13), ("Fire", "naAr", 20), ("Jaḥīm", "jaHiym", 6)):
    target = {row.ref: row for row in find(lemma, definite=True)}
    matching_verses = {ref[:2] for ref in target}
    adjacent = [row for row in people if (row.chapter, row.verse, row.word + 1) in target]
    audit.words(f"Adjacent aṣḥāb plus {name}", adjacent, expected)
    audit.measure(f"Verses with both aṣḥāb and definite {name}",
                  len({r.ref[:2] for r in people} & matching_verses), expected)
    audit.measure(f"Distinct verses containing the adjacent {name} phrase",
                  len({r.ref[:2] for r in adjacent}), expected)
    if name == "Paradise":
        audit.words("Adjacent Paradise phrase excluding the orchard in 68:17",
                    (r for r in adjacent if r.ref[:2] != (68, 17)), expected)
    counts.append(len(adjacent))
if counts[1] + counts[2]:
    audit.measure("Adjacent Paradise to Fire-plus-Jaḥīm ratio", str(Fraction(counts[0], sum(counts[1:]))), "1/2")
audit.save()
