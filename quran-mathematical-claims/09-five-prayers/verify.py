"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Plural ṣalāh lemma", find("Salaw`p", features=("FP",)), 5)
audit.words("All occurrences of the noun lemma", find("Salaw`p"))
audit.spellings("صلوات", "الصلوات")
audit.save()
