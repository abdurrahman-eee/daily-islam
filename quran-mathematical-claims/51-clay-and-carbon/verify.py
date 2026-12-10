"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
clay = find("Tiyn")
audit.words("Ṭīn clay lemma", clay, 12)
audit.words("Ṭīn in the cited adhesive clay verse", (r for r in clay if r.ref[:2] == (37, 11)), 1)
audit.words("Ṭīn in the cited extract of clay verse", (r for r in clay if r.ref[:2] == (23, 12)), 1)
audit.spellings("طين", "الطين")
audit.save()
