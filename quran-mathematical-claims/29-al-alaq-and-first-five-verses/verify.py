"""Check the Code 19 claims about chapter 96 and its opening verses."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, letters, scripture, tokens, verse_body

audit = Audit(__file__)
for edition in EDITIONS:
    data = scripture(edition)
    opening = [verse_body(edition, 96, v) for v in range(1, 6)]
    whole = [verse_body(edition, 96, v) for v in data[96]]
    audit.measure(f"{edition}: chapter 96 counted backward from chapter 114",
                  len(data) - 96 + 1, 19)
    audit.measure(f"{edition}: verses in chapter 96", len(whole), 19)
    audit.measure(f"{edition}: words in first five verses", sum(len(tokens(v)) for v in opening), 19)
    audit.measure(f"{edition}: written base letters in first five verses",
                  sum(len(letters(v)) for v in opening), 76)
    audit.measure(f"{edition}: written base letters in entire chapter",
                  sum(len(letters(v)) for v in whole), 285)
audit.save()
