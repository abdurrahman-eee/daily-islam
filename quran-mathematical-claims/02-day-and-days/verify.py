"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Singular yawm, without attached possessive pronoun",
            find("yawom", features=("M",), possessive=False), 365)
audit.words("All singular yawm", find("yawom", features=("M",)))
plural = find("yawom", features=("MP",)) + find("yawom", features=("FP",))
dual = find("yawom", features=("MD",))
audit.words("Plural yawm alone", plural, 30)
audit.words("Dual and plural yawm", dual + plural, 30)
audit.words("All forms of the yawm lemma", find("yawom"))
audit.spellings("يوم", "اليوم")
audit.save()
