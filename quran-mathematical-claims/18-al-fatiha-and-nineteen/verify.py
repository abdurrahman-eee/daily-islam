"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from math import prod

from quran import Audit, EDITIONS, letters, scripture

audit = Audit(__file__)
for edition in EDITIONS:
    verses = scripture(edition)[1]
    lengths = [len(letters(verse)) for verse in verses.values()]
    concatenated = int("1" + "".join(map(str, verses)))
    encoded_lengths = int("1" + "".join(map(str, lengths)))
    audit.measure(f"{edition}: numbered verses", len(verses), 7)
    audit.measure(f"{edition}: base letters of 1:1", lengths[0], 19)
    audit.measure(f"{edition}: verse letter counts", ", ".join(map(str, lengths)), "19, 17, 12, 11, 19, 18, 43")
    audit.measure(f"{edition}: chapter plus verse number concatenation", concatenated, 11234567)
    audit.measure(f"{edition}: chapter plus verse numbers, remainder mod 19", concatenated % 19, 0)
    audit.measure(f"{edition}: verse length product", prod(lengths), 627005016)
    audit.measure(f"{edition}: verse length product, remainder mod 19", prod(lengths) % 19, 0)
    audit.measure(f"{edition}: chapter plus verse lengths, remainder mod 19", encoded_lengths % 19, 0)
audit.save()
