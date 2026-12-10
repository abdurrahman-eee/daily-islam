"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Garden/Paradise jannah lemma", find("jan~ap"), 77)
audit.words("Definite jannah lemma", find("jan~ap", definite=True), 77)
audit.words("Fire nār lemma", find("naAr"), 77)
audit.words("Hell proper name Jahannam", find("jahan~am"), 77)
audit.spellings("الجنة")
audit.spellings("النار")
audit.save()
