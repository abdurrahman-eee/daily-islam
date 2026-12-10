"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from decimal import Decimal

from quran import Audit, find

audit = Audit(__file__)
verse_words = tuple(row for row in find("vala`v", "miA}ap", "siniyn", "tisoE")
                    if row.ref[:2] == (18, 25))
audit.words("Three, hundred, years and nine word matches", verse_words, 4)
audit.measure("Numerical lemma sequence in 18:25", ", ".join(row.lemma for row in verse_words),
              "vala`v, miA}ap, siniyn, tisoE")
solar_year = Decimal("365.2422")
lunar_year = 12 * Decimal("29.53059")
converted = 300 * solar_year / lunar_year
audit.measure("Years stated by adding nine to 300", 300 + 9, 309)
audit.measure("300 mean solar years expressed in mean lunar years", f"{converted:.6f}")
audit.measure("Conversion rounded to the nearest lunar year", round(converted), 309)
audit.measure("Difference between 300 mean solar years and 309 mean lunar years, in days",
              f"{300 * solar_year - 309 * lunar_year:.3f}")
audit.save()
