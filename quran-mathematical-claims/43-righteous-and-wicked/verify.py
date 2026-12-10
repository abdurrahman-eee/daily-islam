"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Definite plural al-abrār", find("bar~", features=("MP",), definite=True), 6)
audit.words("Definite al-fujjār across noun and adjective tags", find("fuj~aAr", definite=True), 3)
audit.words("Definite fujjār written stem, excluding the distinct fajarah spelling",
            (r for r in find("fuj~aAr", definite=True) if "fuj~aAr" in r.form), 3)
audit.spellings("الأبرار")
audit.spellings("الفجار")
audit.save()
