"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from decimal import Decimal

from quran import Audit, EDITIONS, find, tokens, verse_body

audit = Audit(__file__)
audit.words("Sirius proper name in the corpus", find("$~iEoraY`", tags=("PN",)), 1)
for edition in EDITIONS:
    positions = [(v, word) for v in range(1, 50) for word in tokens(verse_body(edition, 53, v))]
    star = next(i for i, (v, w) in enumerate(positions) if v == 1 and w == "والنجم")
    earth = next(i for i, (v, w) in enumerate(positions) if v == 32 and "أرض" in w)
    sirius = next(i for i, (v, w) in enumerate(positions)
                  if v == 49 and w in {"الشعرى", "الشعري"})
    audit.measure(f"{edition}: words after Earth through Sirius inclusive", sirius - earth, 86)
    audit.measure(f"{edition}: words strictly between the Earth and Sirius", sirius - earth - 1)
    between = sum(len(w) for _, w in positions[star + 1:earth])
    audit.measure(f"{edition}: letters from last letter of star to first of Earth", between + 2, 861)
    audit.measure(f"{edition}: letters strictly between those two letters", between)
audit.measure("Chapter-number ratio 91 divided by 53", f"{Decimal(91) / 53:.6f}", "1.716981")
audit.measure("Difference from the quoted radius of 1.711 solar radii",
              f"{Decimal(91) / 53 - Decimal('1.711'):.6f}")
audit.save()
