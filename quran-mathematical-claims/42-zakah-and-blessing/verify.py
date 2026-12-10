"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Zakāh noun lemma", find("zakaw`p", tags=("N",)), 32)
audit.words("All forms from blessing root B-R-K", find(root="brk"), 32)
audit.words("All forms from the zakāh root Z-K-W", find(root="zkw"))
audit.save()
