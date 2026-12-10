"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
prophets = (
    ("Adam", "A^dam"), ("Idris", "<idoriys"), ("Noah", "nuwH"), ("Hud", "huwd"),
    ("Salih", "Sa`liH2"), ("Abraham", "<iboraAhiym"), ("Lot", "luwT"),
    ("Ishmael", "<isomaAEiyl"), ("Isaac", "<isoHaAq"), ("Jacob", "yaEoquwb"),
    ("Joseph", "yuwsuf"), ("Job", ">ay~uwb"), ("Shuayb", "$uEayob"), ("Moses", "muwsaY`"),
    ("Aaron", "ha`ruwn"), ("Dhul-Kifl", "*uwo"), ("David", "daAwud"),
    ("Solomon", "sulayoma`n"), ("Elijah", "<iloyaAs"), ("Elisha", "{loyasaEa"),
    ("Jonah", "yuwnus"), ("Zechariah", "zakariy~aA"), ("John", "yaHoyaY`"),
    ("Jesus", "EiysaY"), ("Muhammad", "muHam~ad"),
)
names = []
for name, lemma in prophets:
    if name == "Dhul-Kifl":
        # The title is a construct phrase, with the title word immediately before al-kifl.
        pair = find("kifol")
        refs = {(r.chapter, r.verse, r.word - 1) for r in pair if r.ref[:2] in {(21, 85), (38, 48)}}
        matches = [r for r in find() if r.ref in refs]
    else:
        matches = find(lemma, tags=("PN",))
    audit.words(name, matches)
    names.extend(matches)
audit.words("Total occurrences of the selected primary names", names, 510)
audit.words("Rasūl lemma, singular and plural", find("rasuwl", tags=("N",)), 510)
audit.words("All nouns from the R-S-L root", find(tags=("N",), root="rsl"))
audit.words("Names plus Ahmad and the Messiah title", names + list(find(">aHomad", "masiyH")))
audit.save()
