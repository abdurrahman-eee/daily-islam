"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Malak across grammatical numbers", find("malak"), 88)
audit.words("Shayṭān across grammatical numbers", find("$ayoTa`n"), 88)
audit.words("Plural malak", find("malak", features=("MP",)))
audit.words("Plural shayṭān", find("$ayoTa`n", features=("MP",)))
audit.words("Shayṭān plus the proper name Iblīs", find("$ayoTa`n", "<iboliys"))
audit.save()
