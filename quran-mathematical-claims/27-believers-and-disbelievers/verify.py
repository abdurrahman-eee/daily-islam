"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Masculine-plural muʾmin", find("mu&omin", features=("MP",)), 115)
audit.words("Masculine-plural kāfir and kāfirūn",
            find("kaAfir", "ka`firuwn", features=("MP",)), 115)
audit.words("All muʾmin lemma tokens", find("mu&omin"))
audit.words("All kāfir and kāfirūn tokens", find("kaAfir", "ka`firuwn"))
audit.spellings("المؤمنون", "المؤمنين")
audit.spellings("الكافرون", "الكافرين")
audit.save()
