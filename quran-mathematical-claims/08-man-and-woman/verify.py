"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
for name, lemma, singular in (("Man", "rajul", "M"), ("Woman", "{mora>at", "F")):
    audit.words(f"{name}, noun lemma", find(lemma), 24)
    audit.words(f"{name}, grammatical singular", find(lemma, features=(singular,)), 24)
    audit.words(f"{name}, without possessive pronoun suffix",
                find(lemma, possessive=False), 24)
audit.words("Male, dhakar lemma", find("*akar"), 24)
audit.words("Female, unthā lemma", find(">unvaY`"), 24)
audit.spellings("رجل")
audit.spellings("امرأة")
audit.save()
