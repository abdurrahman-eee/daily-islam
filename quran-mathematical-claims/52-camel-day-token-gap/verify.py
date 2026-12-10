"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from decimal import Decimal

from quran import Audit, EDITIONS, find, scripture, tokens, verse_body

audit = Audit(__file__)
first, last = (6, 144), (81, 4)
for label, options in (("All yawm lemma forms", {}),
                       ("All singular yawm", {"features": ("M",)}),
                       ("Singular yawm excluding possessive suffixes", {"features": ("M",), "possessive": False})):
    audit.words(label, (r for r in find("yawom", **options) if first < r.ref[:2] < last), 296)
exclude = ("أيام", "ايام", "يومين", "يومان", "يومئذ", "يوميذ", "يومهم", "يومكم")
for edition in EDITIONS:
    data = scripture(edition)
    words = (w for c, verses in data.items() for v in verses if first < (c, v) < last
             for w in tokens(verse_body(edition, c, v)))
    audit.measure(f"{edition}: yawm substring, applying the published exclusion list",
                  sum("يوم" in w and not any(term in w for term in exclude) for w in words), 296)
audit.measure("Ten mean synodic months in days", f"{Decimal('29.53059') * 10:.3f}")
audit.save()
