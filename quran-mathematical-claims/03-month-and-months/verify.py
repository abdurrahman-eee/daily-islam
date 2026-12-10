"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Singular shahr", find("$ahor", features=("M",)), 12)
audit.words("Dual shahr", find("$ahor", features=("MD",)))
audit.words("Plural shahr", find("$ahor", features=("MP",)))
audit.words("All shahr forms", find("$ahor"))
audit.spellings("شهر", "الشهر")
audit.save()
