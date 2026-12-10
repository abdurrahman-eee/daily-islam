"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Muḥammad proper name", find("muHam~ad", tags=("PN",)), 4)
audit.words("Aḥmad proper name", find(">aHomad", tags=("PN",)), 1)
audit.spellings("محمد")
audit.spellings("أحمد")
audit.save()
