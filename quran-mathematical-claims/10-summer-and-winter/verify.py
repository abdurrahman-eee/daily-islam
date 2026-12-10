"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
summer = find("S~ayof")
winter = find("$~itaA^'")
audit.words("Summer lemma", summer, 1)
audit.words("Winter lemma", winter, 1)
audit.measure("Shared verse", ", ".join(f"{c}:{v}" for c, v in sorted(
    {row.ref[:2] for row in summer} & {row.ref[:2] for row in winter})), "106:2")
audit.spellings("الصيف", "والصيف")
audit.spellings("الشتاء")
audit.save()
