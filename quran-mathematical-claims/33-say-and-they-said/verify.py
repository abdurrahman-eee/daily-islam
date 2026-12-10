"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Qāla lemma, singular masculine imperative", find("qaAla", features=("IMPV", "2MS")), 332)
audit.words("Qāla lemma, plural masculine perfect", find("qaAla", features=("PERF", "3MP")), 332)
audit.spellings("قل")
audit.spellings("قالوا")
audit.save()
