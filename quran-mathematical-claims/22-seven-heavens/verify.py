"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find

audit = Audit(__file__)
heavens = {row.ref: row for row in find("samaA^'", features=("FP",))}
pairs = []
for seven in find("saboE"):
    c, v, w = seven.ref
    for neighbour in (w - 1, w + 1):
        match = heavens.get((c, v, neighbour))
        if match:
            pairs.append((seven, match))
audit.measure("Adjacent phrase pairs, either word order", len(pairs), 7)
audit.words("Numeral positions", (first for first, _ in pairs), 7)
audit.words("Plural heavens noun positions", (second for _, second in pairs), 7)
audit.measure("Verse references", ", ".join(f"{r.chapter}:{r.verse}" for r, _ in pairs),
              "2:29, 17:44, 23:86, 41:12, 65:12, 67:3, 71:15")
audit.save()
