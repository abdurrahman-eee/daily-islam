"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Definite al-dunyā, nouns and adjectives", find("d~unoyaA", definite=True), 115)
audit.words("Definite feminine singular A^xir, nouns and adjectives",
            find("A^xir", definite=True, features=("FS",)), 115)
audit.words("Definite feminine singular A^xir tagged noun",
            find("A^xir", tags=("N",), definite=True, features=("FS",)))
audit.words("All grammatical forms of A^xir", find("A^xir"))
audit.spellings("الدنيا")
audit.spellings("الآخرة")
audit.save()
