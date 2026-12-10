"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, ordinals, verse_gap

audit = Audit(__file__)
sun = find("$amos")
audit.words("Shams lemma tokens used to locate first and last verses", sun, 33)
first, last = sun[0].ref[:2], sun[-1].ref[:2]
audit.measure("Endpoint verses", f"{first[0]}:{first[1]} and {last[0]}:{last[1]}", "2:258 and 91:1")
verse_gap(audit, first, last, 5778)
for edition in EDITIONS:
    order = ordinals(edition)
    audit.measure(f"{edition}: exclusive gap minus the IAU nominal value",
                  order[last] - order[first] - 1 - 5772, 0)
audit.save()
