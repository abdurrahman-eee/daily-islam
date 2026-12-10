"""Test selected Basmala spelling lists against grammatical and contextual rules."""

import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, exact, find, has_heading, scripture

audit = Audit(__file__)
forms = (
    ("ism", ("اسم", "باسم", "الاسم"), 19),
    ("Allah", ("الله", "والله", "بالله", "فلله", "فالله", "تالله",
               "ولله", "وتالله", "أبالله", "لله"), 2698),
    ("al-Raḥmān", ("الرحمن", "بالرحمن", "للرحمن"), 57),
    ("raḥīm", ("الرحيم", "رحيم", "رحيما"), 114),
)
allah = find("{ll~ah", tags=("PN",))

for edition in EDITIONS:
    for name, spellings, expected in forms:
        hits = exact(edition, *spellings)
        label = f"{edition}: {name}, published spelling list in numbered verses"
        audit.measure(label, len(hits), expected)
        audit.hits.extend((label, edition, c, v, w, form, "") for c, v, w, form in hits)
        if name == "ism":
            audit.measure(f"{edition}: adding the Basmala form بسم to the ism list",
                          len(exact(edition, *spellings, "بسم")))
            audit.measure(f"{edition}: tokens in the ism list at 1:1",
                          sum((c, v) == (1, 1) for c, v, _, _ in hits))
        if name == "Allah":
            by_verse = Counter((c, v) for c, v, _, _ in hits)
            missing = Counter(row.ref[:2] for row in allah) - by_verse
            audit.measure(f"{edition}: verses with a missed Allah lemma token",
                          ", ".join(f"{c}:{v}" for c, v in sorted(missing)), "10:59, 27:59")
    headings = sum(has_heading(edition, c) for c in scripture(edition))
    audit.measure(f"{edition}: unnumbered headings contributing one of each formula word", headings, 112)

ism = find("{som")
audit.words("Ism dictionary lemma across grammatical numbers", ism, 19)
audit.words("Singular ism", find("{som", features=("M",)))
audit.words("Singular ism without a recognized possessive suffix",
            find("{som", features=("M",), possessive=False))
audit.words("Ism using the bisomi written form without alif", (r for r in ism if r.form == "bisomi"), 3)
audit.words("Ism using the bi{somi written form with alif", (r for r in ism if r.form == "bi{somi"), 4)

audit.words("Allah proper name across all numbering-preserved verses", allah, 2698)
audit.words("Allah from the two endpoint verses 9:128 and 9:129",
            (r for r in allah if r.ref[:2] in {(9, 128), (9, 129)}), 1)
audit.words("Vocative Allāhumma as its own lemma", find("{ll~ahum~a", tags=("PN",)))
audit.measure("Allah proper name with every unnumbered Basmala heading included",
              len(allah) + sum(has_heading("Uthmani", c) for c in scripture("Uthmani")))

audit.words("Al-Raḥmān definite lemma including the noun and adjective", find("r~aHoma`n", definite=True), 57)
audit.words("Al-Raḥmān noun-tagged only", find("r~aHoma`n", tags=("N",)))
audit.words("Al-Raḥmān adjective-tagged only", find("r~aHoma`n", tags=("ADJ",)))

rahim = find("r~aHiym")
audit.words("Raḥīm all forms in the Corpus lemma", rahim, 114)
audit.words("Raḥīm grammatical masculine singular", find("r~aHiym", features=("MS",)), 114)
human_contexts = {(9, 128, 14), (48, 29, 9)}
audit.words("Two explicitly human uses of the raḥīm lemma",
            (r for r in rahim if r.ref in human_contexts), 2)
audit.words("Raḥīm all forms after excluding only those two human uses",
            (r for r in rahim if r.ref not in human_contexts), 114)
audit.words("Raḥīm definite article only", find("r~aHiym", definite=True))
audit.save()
