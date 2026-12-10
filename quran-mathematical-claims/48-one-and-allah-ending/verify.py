"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, abjad, annotations, find, scripture, tokens, verse_body

audit = Audit(__file__)
audit.measure("Eastern Abjad value of واحد", abjad("واحد"), 19)
audit.words("Wāḥid lemma across all contexts", find("wa`Hid"))
allah = find("{ll~ah")
target = [r for r in allah if r.ref[:2] == (82, 19)]
audit.words("Allah lemma tokens in 82:19", target, 1)
audit.measure("Allah lemma rank from the end",
              len([r for r in allah if r.ref[:2] >= (82, 19)]), 19)
last = {}
for row in annotations():
    last[row.ref[:2]] = row
ends_with_allah = [f"{c}:{v}" for (c, v), row in last.items() if row.lemma == "{ll~ah"]
audit.measure("Verses ending with the Allah lemma", ", ".join(ends_with_allah), "82:19")
for edition in EDITIONS:
    data = scripture(edition)
    audit.measure(f"{edition}: chapters with 19 verses",
                  ", ".join(str(c) for c, v in data.items() if len(v) == 19), "82, 87, 96")
    audit.measure(f"{edition}: final written word in 82:19",
                  tokens(verse_body(edition, 82, 19))[-1], "لله")
    audit.measure(f"{edition}: 74:30 includes the written numeral phrase تسعة عشر",
                  tokens(verse_body(edition, 74, 30))[-2:] == ["تسعة", "عشر"], True)
audit.save()
