"""Count the sun and moon lemmas and compare approximate cycle lengths."""

import sys
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
audit.words("Shams, all sun lemma tokens", find("$amos"), 33)
audit.words("Qamar, all moon lemma tokens", find("qamar"), 27)
audit.spellings("الشمس")
audit.spellings("القمر")
solar_year = Decimal("365.2422")
lunar_year = Decimal("29.53059") * 12
audit.measure("34 lunar years in mean solar years", f"{34 * lunar_year / solar_year:.5f}")
audit.measure("Difference between 34 mean lunar years and 33 mean solar years, in days",
              f"{34 * lunar_year - 33 * solar_year:.3f}")
audit.measure("Mean lunar sidereal orbital period in days, rounded to whole days",
              round(Decimal("27.32166")), 27)
audit.measure("Mean synodic month in days, rounded to whole days",
              round(Decimal("29.53059")))
audit.save()
