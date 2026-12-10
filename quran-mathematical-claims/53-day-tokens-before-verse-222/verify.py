"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, exact, find, scripture, tokens, verse_body

audit = Audit(__file__)
end = (2, 222)
audit.words("Corpus singular yawm through 2:222",
            (r for r in find("yawom", features=("M",)) if r.ref[:2] <= end), 11)
for edition in EDITIONS:
    standalone = [row for row in exact(edition, "يوم", "اليوم") if row[:2] <= end]
    audit.measure(f"{edition}: exact standalone tokens", len(standalone), 11)
    words = [word for c, verses in scripture(edition).items() for v in verses if (c, v) <= end
             for word in tokens(verse_body(edition, c, v)) if "يومين" not in word and "أيام" not in word]
    audit.measure(f"{edition}: substring matches counted at most once per word",
                  sum("يوم" in word for word in words), 11)
    audit.measure(f"{edition}: published nested checks counted once per match",
                  sum(term in word for word in words for term in ("يوم", "اليوم")), 11)
audit.save()
