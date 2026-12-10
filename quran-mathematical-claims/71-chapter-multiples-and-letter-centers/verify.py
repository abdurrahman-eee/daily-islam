"""Generalize the publisher's An-Naḥl and Ṭā Hā comparisons to the whole text."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, abjad, annotations, find, letters, require, tokens
from readings import reading_inputs, tanzil_metadata

FOLDER = Path(__file__).resolve().parent
BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
INITIAL_SYMBOLS = dict(zip("AlmSrkhyETsHqn", "المصركهيعطسحقن"))
FOLDED_FORMS = str.maketrans("ىےیؤئ", "يييوي")


def folded(text):
    return letters(text, unify_alif=True).translate(FOLDED_FORMS)


def chapter_words(verses):
    chapters = defaultdict(list)
    for row in verses:
        words = tuple(tokens(row.text))
        if row.chapter != 1 and row.native_verse == 1 and words[:4] == BASMALA:
            words = words[4:]
        chapter = chapters[row.chapter]
        require(row.native_verse == len(chapter) + 1, f"Nonsequential native verse {row.chapter}:{row.native_verse}")
        chapter.append(words)
    return chapters


def listing(items):
    return ", ".join(map(str, items)) or "none"


def coordinate(ref):
    return ":".join(map(str, ref))


def write_multiples(audit, writer, label, counts, names, standard_numbering):
    eligible = []
    matches = []
    title_matches = []
    for chapter, verses in counts.items():
        selected = verses[chapter - 1::chapter]
        words = sum(selected)
        prefix = sum(len(counts[n]) // chapter for n in range(1, chapter + 1))
        title = abjad(names[chapter])
        if selected:
            eligible.append(chapter)
            if words == prefix:
                matches.append(chapter)
                if words == title:
                    title_matches.append(chapter)
        if chapter == 16:
            audit.measure(f"{label}: chapter 16 selected words and prefix verse count", f"{words} / {prefix}")
        writer.writerow((label, chapter, names[chapter], len(verses), len(selected), words, prefix,
                         title, words - prefix, bool(selected and words == prefix),
                         bool(selected and words == prefix == title)))
    expected = "16" if standard_numbering else "none"
    audit.measure(f"{label}: chapters with at least one eligible verse", len(eligible), 48)
    audit.measure(f"{label}: chapters where word count equals prefix verse count", listing(matches), expected)
    audit.measure(f"{label}: chapters where both counts also equal the title Abjad", listing(title_matches), expected)


def opening_initials():
    initials = defaultdict(str)
    tagged = find(tags=("INL",))
    require(len(tagged) == 30, "Unexpected number of Corpus-tagged initial tokens")
    for row in tagged:
        initials[row.chapter] += "".join(INITIAL_SYMBOLS[ch] for ch in row.form if ch.isalpha())
    require(len(initials) == 29 and len(set("".join(initials.values()))) == 14, "Unexpected Corpus initials coverage")
    return initials


def write_centers(audit, writer, label, chapters, initials, normalize, mode):
    positions = defaultdict(list)
    anchors = set()
    for chapter, verses in chapters.items():
        base_verses = tuple(normalize("".join(words)) for words in verses)
        initial = initials.get(chapter, "")
        if initial:
            observed = "".join(base_verses)[:len(initial)]
            require(folded(observed) == initial, f"Initials differ in {label} chapter {chapter}: {observed}")
        remaining = len(initial)
        for verse, text in enumerate(base_verses, 1):
            for index, letter in enumerate(text, 1):
                ref = chapter, verse, index
                positions[letter].append(ref)
                if remaining:
                    anchors.add(ref)
                    remaining -= 1

    exact, even = [], []
    for letter, refs in sorted(positions.items()):
        middle = len(refs) // 2
        low = refs[(len(refs) - 1) // 2]
        high = refs[middle]
        hits = [ref for ref in dict.fromkeys((low, high)) if ref in anchors]
        if hits:
            (exact if low == high else even).append(f"{letter} at {listing(map(coordinate, hits))}")
        writer.writerow((label, mode, letter, len(refs), coordinate(low), coordinate(high),
                         listing(map(coordinate, hits))))
    audit.measure(f"{label}, {mode}: single letter medians inside disjoint initials", listing(exact), "ط at 20:1:1")
    audit.measure(f"{label}, {mode}: lower or upper even-count centers inside disjoint initials", listing(even), "none")
    if mode == "base":
        ta = positions["ط"]
        audit.measure(f"{label}: written ṭāʾ count", len(ta), 1273)
        audit.measure(f"{label}: ṭāʾ occurrences before and after its median",
                      f"{len(ta) // 2} / {len(ta) - len(ta) // 2 - 1}", "636 / 636")


def corpus_counts():
    counts = defaultdict(Counter)
    for chapter, verse, _ in {row.ref for row in annotations()}:
        counts[chapter][verse] += 1
    return {chapter: [verses[v] for v in sorted(verses)] for chapter, verses in sorted(counts.items())}


def main():
    audit = Audit(__file__)
    names = {int(row.attrib["index"]): row.attrib["name"] for row in tanzil_metadata().findall("suras/sura")}
    require(list(names) == list(range(1, 115)), "Unexpected Tanzil chapter metadata coverage")
    initials = opening_initials()
    with (
        (FOLDER / "chapter-multiples.tsv").open("w", encoding="utf-8", newline="") as chapter_stream,
        (FOLDER / "letter-centers.tsv").open("w", encoding="utf-8", newline="") as letter_stream,
    ):
        chapter_rows = csv.writer(chapter_stream, delimiter="\t", lineterminator="\n")
        letter_rows = csv.writer(letter_stream, delimiter="\t", lineterminator="\n")
        chapter_rows.writerow(("source", "chapter", "title", "native_verses", "selected_verses", "selected_words",
                               "prefix_verses", "title_abjad", "signed_difference", "equal_counts", "equal_all_three"))
        letter_rows.writerow(("source", "normalization", "letter", "frequency", "lower_center",
                              "upper_center", "centers_inside_initials"))
        corpus = corpus_counts()
        for label, verses in reading_inputs():
            chapters = chapter_words(verses)
            counts = {c: list(map(len, words)) for c, words in chapters.items()}
            standard_numbering = all(row.hafs_verses == (row.native_verse,) for row in verses)
            write_multiples(audit, chapter_rows, label, counts, names, standard_numbering)
            write_centers(audit, letter_rows, label, chapters, initials, str, "base")
            write_centers(audit, letter_rows, label, chapters, initials, folded, "folded")
        write_multiples(audit, chapter_rows, "Quranic Arabic Corpus v0.4", corpus, names, True)
    audit.save()


if __name__ == "__main__":
    main()
