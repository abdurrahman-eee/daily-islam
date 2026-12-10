"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
for name, lemma, root in (("Life", "Hayaw`p", "Hyy"), ("Death", "mawot", "mwt")):
    audit.words(f"{name}, noun lemma", find(lemma), 145)
    audit.words(f"{name}, definite noun lemma", find(lemma, definite=True), 145)
    audit.words(f"{name}, all tokens of root {root}", find(root=root), 145)
audit.spellings("الحياة")
audit.spellings("الموت")
audit.save()
