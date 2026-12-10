"""Check the Code 19 claims about chapter 110."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, letters, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    verses = [verse_body(edition, 110, v) for v in scripture(edition)[110]]
    audit.measure(f"{edition}: words in chapter 110", sum(len(tokens(v)) for v in verses), 19)
    audit.measure(f"{edition}: base letters in 110:1", len(letters(verses[0])), 19)
    audit.measure(f"{edition}: words per verse", ", ".join(str(len(tokens(v))) for v in verses))
audit.save()
