"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, abjad, find, has_heading, scripture

audit = Audit(__file__)
audit.measure("Eastern Abjad value of حديد", abjad("حديد"), 26)
audit.measure("Eastern Abjad value of الحديد", abjad("الحديد"), 57)
iron = find("Hadiyd")
audit.words("All occurrences of the ḥadīd lemma", iron)
in_hadid = [row for row in iron if row.chapter == 57]
audit.words("Occurrences in chapter 57", in_hadid, 1)
if len(in_hadid) == 1:
    reference = in_hadid[0]
    audit.measure("Numbered verse containing iron in chapter 57", reference.verse, 25)
    for edition in EDITIONS:
        audit.measure(f"{edition}: position if the unnumbered heading is counted",
                      reference.verse + has_heading(edition, 57), 26)
        audit.measure(f"{edition}: last chapter in the first half by chapter count",
                      len(scripture(edition)) // 2, 57)
audit.save()
