"""Find the longest exact sequences of complete verses and of written words."""

import csv
import sys
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from itertools import chain, count
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, letters, require
from readings import reading_inputs

FOLDER = Path(__file__).resolve().parent
BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
VERSE_SPANS = "23:5–23:8, 70:29–70:32"
WORD_SPANS = "23:5:1–23:9:2, 70:29:1–70:33:2"
MARKED_WORD_SPANS = "23:5:1–23:9:1, 70:29:1–70:33:1"
SAME_FINAL_WORD_FORM = {"Tanzil Simple Plain 1.1", "Tanzil Uthmani Minimal 1.1", "Ḥafṣ Nastaliq transcription"}
BUCKWALTER_BASE = str.maketrans("{", "A", "aiuoFNK~`")


@dataclass(frozen=True)
class Unit:
    ref: tuple[int, ...]
    hafs_verses: tuple[int, ...]
    words: tuple[str, ...]


def reading_units(verses):
    verse_chapters = defaultdict(list)
    word_chapters = defaultdict(list)
    for verse in sorted(verses, key=lambda row: (row.chapter, row.native_verse)):
        chapter, number = verse.chapter, verse.native_verse
        require(number == len(verse_chapters[chapter]) + 1, f"Nonsequential verse at {chapter}:{number}")
        words = tuple(unicodedata.normalize("NFC", word) for word in verse.text.split() if letters(word))
        if chapter != 1 and number == 1:
            if tuple(map(letters, words[:4])) == BASMALA:
                words = words[4:]
        require(words, f"No verse words at {chapter}:{number}")
        verse_chapters[chapter].append(Unit((chapter, number), verse.hafs_verses, words))
        for index, word in enumerate(words, 1):
            word_chapters[chapter].append(Unit((chapter, number, index), verse.hafs_verses, (word,)))
    return tuple(verse_chapters.values()), tuple(word_chapters.values())


def repeat_profile(sequences):
    """Extend every repeated prefix one unit at a time and count exact groups."""
    groups = [[(number, start) for number, seq in enumerate(sequences) for start in range(len(seq))]]
    group_counts, pair_counts = [], []
    for length in count(1):
        extended = []
        for group in groups:
            buckets = defaultdict(list)
            for sequence, start in group:
                end = start + length - 1
                if end < len(sequences[sequence]):
                    buckets[sequences[sequence][end]].append((sequence, start))
            extended.extend(starts for starts in buckets.values() if len(starts) > 1)
        group_counts.append(len(extended))
        pair_counts.append(sum(comb(len(starts), 2) for starts in extended))
        if not extended:
            return group_counts, pair_counts, groups if length > 1 else []
        groups = extended


def coordinate(ref):
    return ":".join(map(str, ref))


def record_scan(summary, evidence, label, unit, mode, scope, partitions, keys):
    group_counts, pair_counts, groups = repeat_profile(keys)
    length = len(group_counts) - 1
    spans = []
    for number, group in enumerate(groups, 1):
        group_spans = []
        for seq, start in group:
            items = partitions[seq]
            stop = start + length
            first, last = items[start], items[stop - 1]
            group_spans.append(f"{coordinate(first.ref)}–{coordinate(last.ref)}")
            if scope == "within chapters":
                evidence.writerow((label, unit, mode, number, length, coordinate(first.ref),
                                   coordinate(last.ref), ",".join(map(str, first.hafs_verses)),
                                   ",".join(map(str, last.hafs_verses)),
                                   " ".join(items[start - 1].words) if start else "",
                                   " ".join(chain.from_iterable(item.words for item in items[start:stop])),
                                   " ".join(items[stop].words) if stop < len(items) else ""))
        spans.append(", ".join(group_spans))

    # A single length-L pair contributes exactly L-k+1 aligned pairs at length k.
    # Any additional pair has a start alignment outside that pair.
    next_length = max((k for k, pairs in enumerate(pair_counts, 1) if pairs > length - k + 1), default=0)
    summary.writerow((label, unit, mode, scope, sum(map(len, partitions)), length, len(groups),
                      sum(map(len, groups)), " / ".join(spans), next_length,
                      ",".join(map(str, group_counts)), ",".join(map(str, pair_counts)),
                      sum(max(0, len(seq) - length) for seq in partitions)))
    return length, " / ".join(spans), next_length


def corpus_scan(audit, summary, evidence):
    by_ref = defaultdict(list)
    for row in annotations():
        by_ref[row.ref].append(row)
    require(len(by_ref) == 77429, "Corpus stems do not cover every word")
    by_chapter = defaultdict(list)
    for ref, rows in by_ref.items():
        by_chapter[ref[0]].append(Unit(ref, (ref[1],), (rows[0].form,)))
    corpus = tuple(by_chapter.values())
    keys = tuple(tuple((item.words[0].translate(BUCKWALTER_BASE),) for item in seq) for seq in corpus)
    length, spans, next_length = record_scan(summary, evidence, "Corpus v0.4", "word", "base Buckwalter",
                                            "within chapters", corpus, keys)
    audit.measure("Corpus v0.4: longest repeated word span", f"{length} at {spans}", f"28 at {WORD_SPANS}")
    audit.measure("Corpus v0.4: longest word repeat outside the winning alignment", next_length, 24)

    # Compare the Corpus tags at the two reported passages, retaining differences.
    left = [rows for ref, rows in by_ref.items() if (23, 5, 1) <= ref <= (23, 9, 2)]
    right = [rows for ref, rows in by_ref.items() if (70, 29, 1) <= ref <= (70, 33, 2)]
    form_differences, tag_differences = [], []
    with (FOLDER / "corpus-alignment.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("position", "first_reference", "second_reference", "first_form", "second_form",
                         "first_stem_tags", "second_stem_tags", "first_lemmas", "second_lemmas"))
        for index, (a, b) in enumerate(zip(left, right, strict=True), 1):
            tags_a, tags_b = [row.tag for row in a], [row.tag for row in b]
            if a[0].form != b[0].form:
                form_differences.append(str(index))
            if tags_a != tags_b:
                tag_differences.append(str(index))
            writer.writerow((index, coordinate(a[0].ref), coordinate(b[0].ref), a[0].form, b[0].form,
                             ",".join(tags_a), ",".join(tags_b), ",".join(row.lemma or "—" for row in a),
                             ",".join(row.lemma or "—" for row in b)))
    audit.measure("Corpus v0.4: aligned word positions", len(left), 28)
    audit.measure("Corpus v0.4: positions with different raw Buckwalter spelling",
                  ", ".join(form_differences), "28")
    audit.measure("Corpus v0.4: positions with different stem tags", ", ".join(tag_differences), "5, 15")


def main():
    audit = Audit(__file__)
    with (
        (FOLDER / "scan-summary.tsv").open("w", encoding="utf-8", newline="") as summary_stream,
        (FOLDER / "longest-matches.tsv").open("w", encoding="utf-8", newline="") as evidence_stream,
    ):
        summary = csv.writer(summary_stream, delimiter="\t", lineterminator="\n")
        evidence = csv.writer(evidence_stream, delimiter="\t", lineterminator="\n")
        summary.writerow(("source", "unit", "comparison", "boundary", "units", "maximum_length",
                          "maximum_groups", "maximum_occurrences", "native_spans", "longest_outside_alignment",
                          "repeated_groups_by_length", "matching_pairs_by_length", "windows_at_maximum_plus_one"))
        evidence.writerow(("source", "unit", "comparison", "group", "length", "native_first", "native_last",
                           "hafs_first_verse_mapping", "hafs_last_verse_mapping", "preceding_unit", "matched_text",
                           "following_unit"))

        for label, verses in reading_inputs():
            verse_chapters, word_chapters = reading_units(verses)
            for unit, chapters, target in (("verse", verse_chapters, (4, VERSE_SPANS)),
                                           ("word", word_chapters, (28, WORD_SPANS))):
                base_keys = tuple(tuple(tuple(map(letters, item.words)) for item in seq) for seq in chapters)
                written_keys = tuple(tuple(item.words for item in seq) for seq in chapters)
                written_target = target
                if unit == "word" and label not in SAME_FINAL_WORD_FORM:
                    written_target = 27, MARKED_WORD_SPANS
                for mode, scope, units, keys, (expected_length, expected_spans) in (
                    ("base letters", "within chapters", chapters, base_keys, target),
                    ("base letters", "chapter crossings allowed", (tuple(chain.from_iterable(chapters)),),
                     (tuple(chain.from_iterable(base_keys)),), target),
                    ("NFC written words", "within chapters", chapters, written_keys, written_target),
                ):
                    size, spans, next_length = record_scan(summary, evidence, label, unit, mode, scope, units, keys)
                    audit.measure(f"{label}, {mode}, {scope}: longest repeated {unit} span",
                                  f"{size} at {spans}", f"{expected_length} at {expected_spans}")
                    if unit == "word" and mode == "base letters" and scope == "within chapters":
                        audit.measure(f"{label}: longest word repeat outside the winning alignment", next_length, 24)
        corpus_scan(audit, summary, evidence)
    audit.save()


if __name__ == "__main__":
    main()
