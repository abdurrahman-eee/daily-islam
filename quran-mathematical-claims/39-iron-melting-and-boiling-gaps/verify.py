"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find, verse_gap

audit = Audit(__file__)
anchors = {(17, 50), (34, 10), (18, 96), (57, 25)}
iron = find("Hadiyd")
audit.words("Iron tokens in the four anchor verses", (r for r in iron if r.ref[:2] in anchors), 4)
verse_gap(audit, (17, 50), (34, 10), 1538, inclusive=True)
verse_gap(audit, (18, 96), (57, 25), 2862)

audit.save()
