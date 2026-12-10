"""Recompute the counts in this claim folder."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
adam = find("A^dam", tags=("PN",))
jesus = find("EiysaY", tags=("PN",))
audit.words("Adam proper name", adam, 25)
audit.words("Jesus proper name", jesus, 25)
audit.measure("Verses with both names",
              ", ".join(f"{c}:{v}" for c, v in sorted({r.ref[:2] for r in adam}
                                                      & {r.ref[:2] for r in jesus})), "3:59")
audit.spellings("آدم", "ءادم", "ادم")
audit.spellings("عيسى")
audit.save()
