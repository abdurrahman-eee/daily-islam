"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from decimal import Decimal

from quran import Audit, find, verse_gap

audit = Audit(__file__)
silver = find("fiD~ap")
audit.words("Silver lemma tokens", silver)
audit.measure("First two silver verse IDs",
              ", ".join(f"{r.chapter}:{r.verse}" for r in silver[:2]), "3:14, 9:34")
celsius = Decimal("961.78")
verse_gap(audit, silver[0].ref[:2], silver[1].ref[:2], int(celsius))
verse_gap(audit, silver[0].ref[:2], (9, 35), round(celsius))
audit.measure("Lemma tokens in the endpoint verse 9:35",
              sum(r.ref[:2] == (9, 35) for r in silver), 0)
audit.save()
