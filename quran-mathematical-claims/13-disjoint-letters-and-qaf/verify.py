"""Recompute the structural claims from the bundled Arabic text."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import defaultdict

from quran import Audit, EDITIONS, find, letters, scripture, tokens, verse_body

audit = Audit(__file__)
initials = find(tags=("INL",))
chapters = defaultdict(list)
for row in initials:
    chapters[row.chapter].append(row)
audit.words("Tagged initial tokens", initials, 30)
audit.measure("Chapters with tagged initial tokens", len(chapters), 29)
audit.measure("Distinct full chapter-opening sequences",
              len({''.join(r.form.replace('^', '') for r in rows) for rows in chapters.values()}), 14)
audit.measure("Distinct letters in initials",
              len({ch for row in initials for ch in row.form if ch.isalpha()}), 14)
for edition in EDITIONS:
    data = scripture(edition)
    def chapter_letters(chapter):
        return ''.join(letters(verse_body(edition, chapter, v)) for v in data[chapter])

    for chapter in (42, 50):
        audit.measure(f"{edition}: qāf (ق) in chapter {chapter}", chapter_letters(chapter).count("ق"), 57)
    yasin = chapter_letters(36)
    audit.measure(f"{edition}: yāʾ + sīn in chapter 36, preserving ى",
                  yasin.count("ي") + yasin.count("س"), 285)
    audit.measure(f"{edition}: yāʾ + sīn in chapter 36, folding ى into ي",
                  yasin.replace("ى", "ي").count("ي") + yasin.count("س"), 285)
    nun = chapter_letters(68).count("ن")
    audit.measure(f"{edition}: written nūn (ن) in chapter 68", nun, 133)
    opening = tokens(verse_body(edition, 68, 1))[0]
    audit.measure(f"{edition}: nūn after replacing the initial with نون",
                  nun - opening.count("ن") + "نون".count("ن"), 133)
    audit.measure(f"{edition}: ṣād (ص) in chapters 7, 19 and 38",
                  sum(chapter_letters(c).count("ص") for c in (7, 19, 38)), 152)
    audit.measure(f"{edition}: ḥāʾ + mīm in chapters 40 through 46",
                  sum(chapter_letters(c).count(char) for c in range(40, 47) for char in "حم"), 2147)
    audit.measure(f"{edition}: kāf + hāʾ + yāʾ + ʿayn + ṣād in chapter 19",
                  sum(chapter_letters(19).count(char) for char in "كهيعص"), 798)
    audit.measure(f"{edition}: same five letters in chapter 19, folding ى into ي",
                  sum(chapter_letters(19).replace("ى", "ي").count(char) for char in "كهيعص"), 798)
audit.save()
