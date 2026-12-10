"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Iblīs proper name", find("<iboliys", tags=("PN",)), 11)
audit.words("Aʿūdhu, first person singular imperfect", find("Eu*o", features=("1S", "IMPF")), 11)
audit.words("Form-I refuge verb, first person singular across tenses", find("Eu*o", features=("1S",)), 11)
audit.words("First person singular across form I and form IV", find("Eu*o", ">uEiy*u", features=("1S",)), 11)
audit.words("All tokens from the refuge root", find(root="Ew*"))
audit.spellings("أعوذ", "وأعوذ")
audit.save()
