"""Check the published Tawafuq counts and the annotated Hüsrev scan."""

import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, ordinals, require
from readings import tanzil_metadata

FOLDER = Path(__file__).resolve().parent
ALLAH = "{ll~ah"
QURAN = "quro'aAn"
FURQAN = "furoqaAn"
PAGE_49_RANGE = {(2, verse) for verse in range(283, 287)}


def coord(ref):
    return ":".join(map(str, ref))


def check_published_counts(audit, counts, entries, headers):
    audit.measure("Nursi: Allah in numbered verses of chapter 2", counts[2], 282)
    audit.measure("Nursi: numbered verses in chapter 2",
                  sum(c == 2 for c, _ in ordinals("Uthmani")), 286)
    audit.measure("Nursi: Allah in numbered verses of chapter 3", counts[3], 209)
    total = sum(counts.values())
    audit.measure("Nursi: whole-Quran Allah lemma in numbered verses", total, 2806)
    audit.measure("Nursi: whole-Quran Allah lemma with the unnumbered Basmala headings",
                  total + len(headers), 2806)
    three_chapters = {4, 5, 6}
    three_verses = sum(c in three_chapters for c, _ in ordinals("Uthmani"))
    three_names = sum(counts[c] for c in three_chapters)
    audit.measure("Nursi: numbered verses of chapters 4–6", three_verses, 464)
    audit.measure("Nursi: Allah lemma in numbered verses of chapters 4–6", three_names, 461)
    audit.measure("Chapters 4–6: Allah lemma including their three headings", three_names + 3, 464)
    audit.measure("Chapters 4–6: word count with headings equals their numbered verse count",
                  three_names + 3 == three_verses, True)

    quran = [row for row in entries if row.lemma == QURAN]
    verses = Counter((row.chapter, row.verse) for row in quran)
    audit.measure("Barla B-380: Quran lemma in the numbered text", len(quran), 69)
    audit.measure("Number of distinct verses containing the Quran lemma", len(verses), 69)
    audit.measure("Verses with two Quran lemma tokens",
                  ", ".join(coord(ref) for ref, count in verses.items() if count > 1), "17:78")
    audit.measure("Corpus: Quran lemma tagged as a proper noun", sum(row.tag == "PN" for row in quran), 68)
    audit.measure("Corpus: Quran lemma tagged as a common noun",
                  ", ".join(coord(row.ref) for row in quran if row.tag == "N"), "75:17:4, 75:18:4")
    audit.measure("Corpus: Furqan lemma positions without a semantic selection",
                  ", ".join(coord(row.ref) for row in entries if row.lemma == FURQAN))


def ratio(a, b):
    low, high = sorted((a, b))
    if low == 0:
        return "contains zero"
    for factor in (1, 2, 3):
        if high == factor * low:
            return f"1:{factor}"
    return "other"


def check_pages(audit, counts, headers, pages_by_verse):
    totals = {p: counts[p] + headers[p] for p in range(1, 605)}
    with (
        (FOLDER / "page-name-counts.tsv").open("w", encoding="utf-8", newline="") as count_stream,
        (FOLDER / "page-ratio-tests.tsv").open("w", encoding="utf-8", newline="") as ratio_stream,
    ):
        count_rows = csv.writer(count_stream, delimiter="\t", lineterminator="\n")
        count_rows.writerow(("madani_page", "first_verse", "last_verse", "allah_lemma_numbered",
                             "unnumbered_headings", "allah_including_headings"))
        for p, refs in pages_by_verse.items():
            count_rows.writerow((p, coord(refs[0]), coord(refs[-1]), counts[p], headers[p], totals[p]))
        ratio_rows = csv.writer(ratio_stream, delimiter="\t", lineterminator="\n")
        ratio_rows.writerow(("text", "comparison", "all_pairs", "both_positive",
                             "equal", "one_half", "one_third", "matching", "fraction_of_positive_percent"))
        scopes = (
            ("adjacent", list(pairwise(range(1, 605)))),
            ("adjacent, first page odd", [(p, p + 1) for p in range(1, 604, 2)]),
            ("adjacent, first page even", [(p, p + 1) for p in range(2, 604, 2)]),
            ("one page between", [(p, p + 2) for p in range(1, 603)]),
        )
        for title, page_counts in (("numbered verses", counts), ("with headings", totals)):
            for scope, pairs in scopes:
                observed = Counter(ratio(page_counts[a], page_counts[b]) for a, b in pairs)
                positive = len(pairs) - observed["contains zero"]
                matching = sum(observed[f"1:{n}"] for n in (1, 2, 3))
                percent = f"{100 * matching / positive:.2f}%"
                ratio_rows.writerow((title, scope, len(pairs), positive, observed["1:1"],
                                     observed["1:2"], observed["1:3"], matching, percent))
                audit.measure(f"Madani {title}, {scope}: qualifying pairs out of positive pairs",
                              f"{matching}/{positive} ({percent})")
                audit.measure(f"Madani {title}, {scope}: exact ratios occur in a majority of positive pairs",
                              2 * matching > positive, True if scope == "adjacent" else None)


def check_scan(audit, words):
    with (FOLDER / "sources" / "husrev-scan-48.tsv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    allah_on_scan = {coord(row.ref) for row in words if row.lemma == ALLAH
                     and (row.chapter, row.verse) in PAGE_49_RANGE}
    annotated = {row["verse_word"] for row in rows}
    require(len(annotated) == len(rows), "Duplicate visual reference")
    audit.measure("Hüsrev scan: highlighted Allah word IDs for 2:283–286 match Corpus",
                  annotated == allah_on_scan, True)
    audit.measure("Hüsrev scan: highlighted occurrences in the selected page", len(rows), 7)
    columns = defaultdict(list)
    for row in rows:
        x0, y0, x1, y1 = (int(row[key]) for key in ("ink_left", "ink_top", "ink_right", "ink_bottom"))
        require(int(row["crop_left"]) <= x0 <= x1 < int(row["crop_right"])
                and int(row["crop_top"]) <= y0 <= y1 < int(row["crop_bottom"]),
                f"Invalid ink rectangle at {row['verse_word']}")
        columns[row["column"]].append((x0, x1))
    for column, expected in (("left", 2), ("middle", 2), ("right", 3)):
        spans = columns[column]
        low, high = max(a for a, _ in spans), min(b for _, b in spans)
        audit.measure(f"Hüsrev scan: {column} aligned word count", len(spans), expected)
        audit.measure(f"Hüsrev scan: {column} ink spans share x coordinates", low <= high, True)
        audit.measure(f"Hüsrev scan: {column} shared inclusive x range", f"{low}–{high}")


def main():
    entries = annotations()
    words = [row for row in entries if row.lemma in {ALLAH, QURAN, FURQAN}]
    verse_numbers = ordinals("Uthmani")
    pages = [verse_numbers[int(row.get("sura")), int(row.get("aya"))]
             for row in tanzil_metadata().findall("pages/page")]
    require(len(pages) == 604 and pages == sorted(set(pages)) and pages[0] == 1, "Unexpected page map")
    by_page = defaultdict(list)
    for ref, number in verse_numbers.items():
        by_page[bisect_right(pages, number)].append(ref)
    header_chapters = [c for c in range(2, 115) if c != 9]
    header_pages = Counter(bisect_right(pages, verse_numbers[c, 1]) for c in header_chapters)
    allah = [row for row in words if row.lemma == ALLAH]
    name_counts = Counter(bisect_right(pages, verse_numbers[row.chapter, row.verse]) for row in allah)
    audit = Audit(__file__)
    audit.measure("Madani: the debt verse used as the page unit occupies all of page 48",
                  by_page[48] == [(2, 282)], True)
    audit.measure("Madani: the text range of the sample Hüsrev scan is on page 49",
                  set(by_page[49]) == PAGE_49_RANGE, True)
    check_published_counts(audit, Counter(row.chapter for row in allah), words, header_chapters)
    check_pages(audit, name_counts, header_pages, by_page)
    check_scan(audit, words)
    audit.save()


if __name__ == "__main__":
    main()
