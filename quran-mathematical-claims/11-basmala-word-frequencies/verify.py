"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Name, all occurrences of ism", find("{som"), 19)
audit.words("Allah lemma in the complete numbered text", find("{ll~ah"), 2698)
audit.words("Allah lemma with 9:128–129 excluded for comparison",
            (row for row in find("{ll~ah") if row.ref[:2] not in {(9, 128), (9, 129)}), 2698)
audit.words("Al-Raḥmān lemma", find("r~aHoma`n"), 57)
audit.words("Al-Raḥīm reading, all raḥīm lemma tokens", find("r~aHiym"), 114)
audit.words("Raḥīm, masculine singular only", find("r~aHiym", features=("MS",)), 114)
audit.words("Raḥīm, definite only", find("r~aHiym", definite=True), 114)
audit.save()
