"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find, verse_gap

audit = Audit(__file__)
audit.words("Gold tokens in 3:14 and 22:23",
            (r for r in find("*ahab") if r.ref[:2] in {(3, 14), (22, 23)}), 2)
audit.words("Fire at 10:8 and heat at 35:21",
            (r for r in find("naAr", "Haruwr") if r.ref[:2] in {(10, 8), (35, 21)}), 2)
verse_gap(audit, (3, 14), (10, 8), 1064)
verse_gap(audit, (22, 23), (35, 21), 1064, inclusive=True)
audit.words("Allah tokens from 3:14 through 3:97 inclusive",
            (r for r in find("{ll~ah") if (3, 14) <= r.ref[:2] <= (3, 97)), 79)
audit.save()
