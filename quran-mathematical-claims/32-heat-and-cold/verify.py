"""Check the claimed 4:4 balance under explicit Arabic lemma selections."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Heat, ḥarr lemma", find("Har~"), 4)
audit.words("Heat, ḥarr and ḥarūr", find("Har~", "Haruwr"), 4)
audit.words("Cold, bard lemma", find("barod"), 4)
audit.words("Cold, bard and bārid", find("barod", "baArid"), 4)
audit.words("Cold-side words including barad (hail)", find("barod", "baArid", "barad"), 4)
audit.words("All annotations of the Ḥ-R-R root", find(root="Hrr"))
audit.words("All annotations of the B-R-D root", find(root="brd"))
audit.save()
