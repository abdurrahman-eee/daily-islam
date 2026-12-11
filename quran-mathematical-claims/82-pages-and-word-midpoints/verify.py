"""Compare page counts, juz boundaries and word midpoints across mushaf layouts."""

import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import accumulate, pairwise
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, ordinals, require, scripture, tokens, verse_body
from readings import reading_inputs, tanzil_metadata
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
MADANI = "Madani 604"
MID_PAGES = {MADANI: 302, "IndoPak 16-line": 272, "IndoPak 15-line": 302, "IndoPak 13-line": 420}
TAGGED_WORD = (18, 19, 34)


def location(ref):
    return ":".join(map(str, ref))


def starts_from_xml(metadata, tag, size):
    rows = metadata.findall(f"{tag}/*")
    require([int(row.get("index")) for row in rows] == list(range(1, size + 1)), f"Invalid {tag} sequence")
    return [(int(row.get("sura")), int(row.get("aya")), 1) for row in rows]


def read_indopak(refs):
    counts = {}
    with (FOLDER / "sources" / "indopak-verse-word-counts.tsv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            counts[int(row["chapter"]), int(row["verse"])] = int(row["written_words"])
    require(list(counts) == refs and sum(counts.values()) == 77432, "Unexpected IndoPak word counts")
    layouts = defaultdict(list)
    with (FOLDER / "sources" / "indopak-page-starts.tsv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            starts = layouts[row["layout"]]
            require(int(row["data_page"]) == len(starts) + 1, "Out-of-order IndoPak page")
            starts.append(tuple(int(row[key]) for key in ("chapter", "verse", "word_in_verse")))
    require({layout: len(starts) for layout, starts in layouts.items()} ==
            {"IndoPak 16-line": 548, "IndoPak 15-line": 610, "IndoPak 13-line": 847}, "Invalid layout coverage")
    return counts, layouts


def inspect(audit, writer, layout, source, counts, starts, juz):
    refs = list(counts)
    offsets = list(accumulate(counts.values(), initial=0))
    verse_index = {ref: i for i, ref in enumerate(refs)}
    total = offsets[-1]

    def rank(ref):
        index = verse_index[ref[:2]]
        word = ref[2]
        require(1 <= word <= counts[ref[:2]], f"Out-of-range word in {ref}")
        return offsets[index] + word

    def coord(word):
        index = bisect_right(offsets, word - 1) - 1
        return (*refs[index], word - offsets[index])

    page_starts = [rank(ref) for ref in starts]
    require(page_starts[0] == 1 and all(x < y for x, y in pairwise(page_starts)), "Page boundaries must increase")
    label = f"{layout}, {source}"
    pages = [bisect_right(page_starts, rank(ref)) for ref in juz]
    midpoint_ranks = sorted({(total + 1) // 2, total // 2 + 1})
    midpoint_pages = sorted({bisect_right(page_starts, word) for word in midpoint_ranks})
    midpoint_refs = [coord(word) for word in midpoint_ranks]
    mid_verses = sorted({ref[:2] for ref in midpoint_refs})
    midpoint_display = ", ".join(map(location, midpoint_refs))
    break_rank = page_starts[len(starts) // 2] - 1
    tagged_rank = rank(TAGGED_WORD)
    tagged_page = bisect_right(page_starts, tagged_rank)
    audit.measure(f"{label}: word midpoint verse", ", ".join(map(location, mid_verses)), "18:77")
    audit.measure(f"{label}: data page containing the middle word or words",
                  ", ".join(map(str, midpoint_pages)), str(MID_PAGES[layout]))
    audit.measure(f"{label}: Juz 16 starts on the same page as the word midpoint",
                  "yes" if midpoint_pages == [pages[15]] else "no", "yes")
    audit.measure(f"{label}: word rank and details of midpoint",
                  f"{total} words, {midpoint_ranks} at {midpoint_display}")
    audit.measure(f"{label}: words before and after the floor-half page boundary",
                  f"{break_rank} / {total - break_rank}")
    audit.measure(f"{label}: wal-yatalattaf at a middle word rank",
                  "yes" if tagged_rank in midpoint_ranks else "no", "yes")
    audit.measure(f"{label}: page and rank of wal-yatalattaf",
                  f"{tagged_page} / {tagged_rank}")
    for page, (start, stop) in enumerate(pairwise(page_starts + [total + 1]), 1):
        writer.writerow((layout, source, page, location(coord(start)), location(coord(stop - 1)),
                         stop - start, stop - 1))
    at_top = [rank(ref) == page_starts[page - 1] for ref, page in zip(juz, pages, strict=True)]
    return pages, at_top


def record_juz(audit, writer, layout, starts, pages, at_top, juz):
    if layout == MADANI:
        gaps = Counter(last - first for first, last in pairwise(pages))
        matches = sum(page == 20 * (j - 1) + 2 for j, page in enumerate(pages, 1) if j > 1)
        audit.measure("Madani: Juz 2–30 containing page matches of 20(j − 1) + 2", matches, 27)
        audit.measure("Madani: juz starts at the top of the containing page", sum(at_top), 26)
        audit.measure("Madani: gaps between juz-containing pages (19 / 20 / 21)",
                      " / ".join(str(gaps[n]) for n in (19, 20, 21)), "2 / 24 / 3")
    for j, (ref, page, top) in enumerate(zip(juz, pages, at_top, strict=True), 1):
        writer.writerow((layout, j, location(ref[:2]), page, location(starts[page - 1]),
                         "yes" if top else "no", 20 * (j - 1) + 2 if layout == MADANI and j > 1 else "—"))


def letter_midpoints(audit, page_by_ayah):
    for edition in ("Uthmani", "Simple Plain"):
        word_lengths = [(c, v, i, w) for c, verses in scripture(edition).items()
                        for v in verses for i, w in enumerate(tokens(verse_body(edition, c, v)), 1)]
        sizes = [0, *accumulate(len(w) for _, _, _, w in word_lengths)]
        middle = (sizes[-1] + 1) // 2
        index = bisect_right(sizes, middle - 1) - 1
        c, v, w, form = word_lengths[index]
        letter = form[middle - sizes[index] - 1]
        audit.measure(f"{edition}: middle base letter and Madani page",
                      f"{letter} in {c}:{v}:{w}, p. {page_by_ayah[c, v]}")
        tagged_word = next(i for i, word in enumerate(word_lengths) if word[:3] == TAGGED_WORD)
        fa_rank = sizes[tagged_word + 1]
        audit.measure(f"{edition}: final fa in wal-yatalattaf at a middle base-letter rank",
                      "yes" if fa_rank in {(sizes[-1] + 1) // 2, sizes[-1] // 2 + 1} else "no", "yes")


def main():
    audit = Audit(__file__)
    refs = list(ordinals("Uthmani"))
    metadata = tanzil_metadata()
    madani = starts_from_xml(metadata, "pages", 604)
    juz = starts_from_xml(metadata, "juzs", 30)
    indopak, layouts = read_indopak(refs)
    verse_ordinals = {ref: i for i, ref in enumerate(refs)}
    madani_starts = [verse_ordinals[start[:2]] for start in madani]
    pages_by_ayah = {ref: bisect_right(madani_starts, i) for i, ref in enumerate(refs)}
    median_verses = refs[(len(refs) - 1) // 2:len(refs) // 2 + 1]
    audit.measure("Madani: middle two verses by ordinal",
                  ", ".join(map(location, median_verses)), "26:186, 26:187")
    audit.measure("Madani: page containing both middle verses",
                  ", ".join(str(pages_by_ayah[ref]) for ref in median_verses), "375, 375")
    with (
        (FOLDER / "page-word-counts.tsv").open("w", encoding="utf-8", newline="") as page_stream,
        (FOLDER / "juz-starts.tsv").open("w", encoding="utf-8", newline="") as juz_stream,
    ):
        pages = csv.writer(page_stream, delimiter="\t", lineterminator="\n")
        divisions = csv.writer(juz_stream, delimiter="\t", lineterminator="\n")
        pages.writerow(("layout", "word_source", "data_page", "first_word", "last_word", "words", "cumulative_words"))
        divisions.writerow(("layout", "juz", "first_verse", "data_page", "first_word_of_page",
                            "starts_at_top", "madani_formula_juz_2_to_30"))
        for source, rows in reading_inputs():
            if any(row.hafs_verses != (row.native_verse,) for row in rows):
                continue
            keys = reading_keys(rows, "letters")
            require(list(keys) == refs, f"Verses cannot be mapped to the Madani layout for {source}")
            counts = {ref: len(words) for ref, words in keys.items()}
            require(keys[TAGGED_WORD[:2]][TAGGED_WORD[2] - 1] == "وليتلطف", f"Unexpected tagged word in {source}")
            madani_juz = inspect(audit, pages, MADANI, source, counts, madani, juz)
            if source == "Tanzil Uthmani 1.0.2":
                record_juz(audit, divisions, MADANI, madani, *madani_juz, juz)
        words = {row.ref for row in annotations()}
        require(len(words) == 77429, "Unexpected Corpus word coverage")
        counts = Counter(ref[:2] for ref in words)
        inspect(audit, pages, MADANI, "Corpus v0.4", {ref: counts[ref] for ref in refs}, madani, juz)
        for layout, starts in layouts.items():
            indopak_juz = inspect(audit, pages, layout, "Waqar IndoPak", indopak, starts, juz)
            record_juz(audit, divisions, layout, starts, *indopak_juz, juz)
    letter_midpoints(audit, pages_by_ayah)
    audit.save()


if __name__ == "__main__":
    main()
