"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, has_heading, ordinals

audit = Audit(__file__)
target = 57, 25
audit.words("Iron lemma in 57:25", (r for r in find("Hadiyd") if r.ref[:2] == target), 1)
for edition in EDITIONS:
    ordinal = ordinals(edition)[target]
    audit.measure(f"{edition}: ordinal in numbered verses", ordinal, 5100)
    heading_count = sum(has_heading(edition, c) for c in range(1, target[0] + 1))
    audit.measure(f"{edition}: ordinal including earlier unnumbered headings", ordinal + heading_count)
    audit.measure(f"{edition}: difference from the approximate 5,150 km reference", 5150 - ordinal)
audit.save()
