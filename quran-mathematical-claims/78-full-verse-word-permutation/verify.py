"""Find complete verses that use exactly the same words in different orders."""

import csv
import sys
from collections import defaultdict, deque
from itertools import combinations
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, require
from readings import reading_inputs
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
EXPECTED_PAIR = "23:83 / 27:68"
EXPECTED_ORDER = "1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11, 12"
# Drop vowels, tatweel and small marks using the Corpus Buckwalter table.
BUCKWALTER_BASE = str.maketrans("{", "A", 'aiuoFNK~`^#_:@"[;,!.-+%]/ ')


def coordinate(ref):
    chapter, *verses = ref
    return f"{chapter}:" + "+".join(map(str, verses))


def changed_order_pairs(verses, *, unit):
    groups = defaultdict(list)
    for ref, words in verses.items():
        items = words if unit == "words" else "".join(words)
        groups[tuple(sorted(items))].append(ref)
    return sorted((a, b) for group in groups.values() for a, b in combinations(group, 2)
                  if verses[a] != verses[b])


def word_order(first, second):
    positions = defaultdict(deque)
    for position, word in enumerate(first, 1):
        positions[word].append(position)
    order = [positions[word].popleft() for word in second]
    swaps = sum(a > b for a, b in combinations(order, 2))
    return ", ".join(map(str, order)), swaps


def record_scan(audit, writer, source, rule, verses, hafs_refs, *, unit):
    pairs = changed_order_pairs(verses, unit=unit)
    mapped_pairs = set()
    for a, b in pairs:
        left, right = verses[a], verses[b]
        mapped = f"{coordinate(hafs_refs[a])} / {coordinate(hafs_refs[b])}"
        mapped_pairs.add(mapped)
        order, swaps = word_order(left, right) if unit == "words" else ("", "")
        writer.writerow((source, rule, coordinate(a), coordinate(b), coordinate(hafs_refs[a]),
                         coordinate(hafs_refs[b]), len(left), len(right), sum(map(len, left)),
                         order, swaps, " ".join(left), " ".join(right)))
        if unit == "words" and mapped == EXPECTED_PAIR:
            audit.measure(f"{source}: {rule}, word positions in second verse",
                          order, EXPECTED_ORDER)
            audit.measure(f"{source}: {rule}, minimum adjacent swaps for the pair", swaps, 2)
    label = f"{source}: {rule}, distinct verse pairs in Ḥafṣ coordinates"
    audit.measure(label, "; ".join(sorted(mapped_pairs)), EXPECTED_PAIR if unit == "words" else None)
    if unit == "words":
        audit.measure(f"{source}: {rule}, count of distinct verse pairs", len(pairs), 1)
    return mapped_pairs


def corpus_words():
    forms = {entry.ref: entry.form for entry in annotations()}
    require(len(forms) == 77429, "Corpus stems do not cover every word")
    verses = defaultdict(list)
    for (chapter, verse, position), form in forms.items():
        words = verses[chapter, verse]
        require(position == len(words) + 1, f"Nonsequential Corpus word at {chapter}:{verse}:{position}")
        words.append(form)
    return {ref: tuple(words) for ref, words in verses.items()}


def main():
    audit = Audit(__file__)
    letter_pairs = []
    with (FOLDER / "matched-pairs.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("source", "rule", "native_first", "native_second", "hafs_first",
                         "hafs_second", "first_word_count", "second_word_count", "first_nonspace_codepoints",
                         "second_order_from_first", "minimum_adjacent_word_swaps", "first_words", "second_words"))
        for source, rows in reading_inputs():
            hafs_refs = {(row.chapter, row.native_verse): (row.chapter, *row.hafs_verses) for row in rows}
            audit.measure(f"{source}: eligible pairs of native verses", comb(len(rows), 2))
            base = reading_keys(rows, "letters")
            record_scan(audit, writer, source, "base written words", base, hafs_refs, unit="words")
            record_scan(audit, writer, source, "words with written marks",
                        reading_keys(rows, "written"), hafs_refs, unit="words")
            letter_pairs.append(record_scan(audit, writer, source, "base letters across words",
                                            base, hafs_refs, unit="letters"))

        raw = corpus_words()
        refs = {ref: ref for ref in raw}
        audit.measure("Corpus v0.4: complete verses", len(raw), 6236)
        record_scan(audit, writer, "Corpus v0.4", "raw Buckwalter words", raw, refs, unit="words")
        base = {ref: tuple(word.translate(BUCKWALTER_BASE) for word in words) for ref, words in raw.items()}
        record_scan(audit, writer, "Corpus v0.4", "base Buckwalter words", base, refs, unit="words")
        record_scan(audit, writer, "Corpus v0.4", "base Buckwalter letters across words",
                    base, refs, unit="letters")

    audit.measure("Pairs with the same base-letter multiset in every Arabic snapshot",
                  "; ".join(sorted(set.intersection(*letter_pairs))), EXPECTED_PAIR)
    audit.save()


if __name__ == "__main__":
    main()
