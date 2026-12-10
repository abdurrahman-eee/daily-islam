"""Compare Al-Ḥijr and Ṣād by letters and ordered word sequences."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import chain, combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, require
from readings import reading_inputs
from verse_pairs import CREATION_ACCOUNTS, matching_edges, reading_keys

FOLDER = Path(__file__).resolve().parent
PAIR = (15, 38)


def listing(items):
    return ", ".join(map(str, items)) or "none"


def get_passage(rows, keys, chapter, start, end):
    return [keys[chapter, row.native_verse] for row in rows if row.chapter == chapter
            and (start is None or any(start <= n <= end for n in row.hafs_verses))]


def ngrams(verses, n, cross_boundary):
    lines = [tuple(chain.from_iterable(verses))] if cross_boundary else verses
    return Counter(line[i:i + n] for line in lines for i in range(len(line) - n + 1))


def letter_counts(verses):
    return Counter("".join(chain.from_iterable(verses)))


def compare_letters(audit, source, rows, keys, verse_pairs, tables, scenes):
    chapter_counts = defaultdict(Counter)
    for (c, v), words in keys.items():
        for index, letter in enumerate("".join(words), 1):
            chapter_counts[c][letter] += 1
            if c in PAIR and letter == "ج":
                tables["positions"].append((source, c, v, index))
    raw_jim = Counter()
    for row in rows:
        raw_jim[row.chapter] += row.text.count("ج")
    require(all(chapter_counts[c]["ج"] == n for c, n in raw_jim.items()), f"Independent jīm count differs for {source}")
    first, second = (chapter_counts[c] for c in PAIR)
    for c, counts in chapter_counts.items():
        tables["chapters"].append((source, c, counts["ج"]))
    for char in sorted(first.keys() | second.keys()):
        tables["letters"].append((source, char, first[char], second[char], first[char] - second[char]))
    audit.measure(f"{source}: jīm counts in chapters 15 and 38", f"{first['ج']} / {second['ج']}", "43 / 36")
    audit.measure(f"{source}: all chapters that have 43 written jīm letters",
                  listing(c for c, counts in chapter_counts.items() if counts["ج"] == 43), "15")
    audit.measure(f"{source}: jīm difference and exact verse matches",
                  f"{first['ج'] - second['ج']} / {len(verse_pairs[PAIR])}", "7 / 7")
    comparable = [(a, b, len(hits)) for (a, b), hits in sorted(verse_pairs.items())
                  if abs(chapter_counts[a]["ج"] - chapter_counts[b]["ج"]) == len(hits)]
    audit.measure(f"{source}: all chapter pairs where jīm difference equals the exact verse-match count",
                  listing(f"{a}/{b} ({n})" for a, b, n in comparable), "15/38 (7), 21/27 (1)")
    audit.measure(f"{source}: all letters whose chapter counts differ by seven",
                  listing(ch for ch in sorted(first.keys() | second.keys()) if abs(first[ch] - second[ch]) == 7))
    scene_counts = {c: letter_counts(verses) for c, verses in scenes.items()}
    audit.measure(f"{source}: wāw counts in the two creation passages",
                  f"{scene_counts[15]['و']} + {scene_counts[38]['و']}", "25 + 18")
    for a, b in combinations(sorted(scenes), 2):
        left, right = scene_counts[a], scene_counts[b]
        hits = listing(ch for ch, n in sorted((left + right).items()) if n == 43)
        gram_count = sum((ngrams(scenes[a], 2, True) & ngrams(scenes[b], 2, True)).values())
        tables["controls"].append((source, a, b, left["و"], right["و"], hits, gram_count))


def compare_sequences(audit, source, rows, keys, aligned, scenes, tables):
    exact = [keys[15, v] for v, _ in aligned]
    audit.measure(f"{source}: written words in the seven exact verses", sum(map(len, exact)), 36)
    audit.measure(f"{source}: base letters in the seven exact verses", sum(letter_counts(exact).values()),
                  157 if source == "Tanzil Simple Plain 1.1" else 155)

    core = [get_passage(rows, keys, c, start, end) for c, start, end in ((15, 29, 40), (38, 72, 83))]
    opening = [get_passage(rows, keys, c, start, end) for c, start, end in ((15, 28, 40), (38, 71, 83))]
    chapters = [get_passage(rows, keys, c, None, None) for c in PAIR]
    ranges = (("exact alignment span", core), ("announcement through last exact match", opening),
              ("creation accounts", [scenes[c] for c in PAIR]), ("whole chapters", chapters))
    for label, (left, right) in ranges:
        for n, cross in ((1, False), (2, False), (2, True), (3, False), (3, True)):
            a, b = ngrams(left, n, cross), ngrams(right, n, cross)
            shared = a & b
            tables["profile"].append((source, label, n, cross, sum(map(len, left)), sum(map(len, right)),
                                       len(shared), sum(shared.values())))
            if (label, n, cross) in (("exact alignment span", 2, True),
                                     ("announcement through last exact match", 3, True)):
                for words, count in sorted(shared.items()):
                    tables["phrases"].append((source, label, n, " ".join(words), a[words], b[words], count))

    plain = source == "Tanzil Simple Plain 1.1"
    for n, pair, label in ((2, core, "shared two-word sequences in the exact alignment span"),
                           (3, opening, "shared three-word sequences from the announcement through the last exact match")):
        left, right = pair
        audit.measure(f"{source}: {label}, with verse boundaries open",
                      sum((ngrams(left, n, True) & ngrams(right, n, True)).values()), 44 if plain else 43)
        audit.measure(f"{source}: {label}, only within verses",
                      sum((ngrams(left, n, False) & ngrams(right, n, False)).values()))
    if plain:
        combined = [(" ".join(chain.from_iterable(text)).replace("يا إبليس", "يإبليس").split(),) for text in core]
        audit.measure(f"{source}: two-word sequence count after joining the vocative يا to إبليس",
                      sum((ngrams(combined[0], 2, True) & ngrams(combined[1], 2, True)).values()), 43)


def main():
    audit = Audit(__file__)
    tables = defaultdict(list)
    for source, rows in reading_inputs():
        keys = reading_keys(rows, "letters")
        verse_pairs = matching_edges(keys)
        scenes = {c: get_passage(rows, keys, c, *bounds) for c, bounds in CREATION_ACCOUNTS.items()}
        compare_letters(audit, source, rows, keys, verse_pairs, tables, scenes)
        compare_sequences(audit, source, rows, keys, verse_pairs[PAIR], scenes, tables)
    schemas = {
        "chapters": ("chapter-jim-counts.tsv", ("snapshot", "chapter", "jim")),
        "letters": ("hijr-sad-letter-counts.tsv", ("snapshot", "base_letter", "hijr", "sad", "hijr_minus_sad")),
        "positions": ("jim-occurrences.tsv", ("snapshot", "chapter", "native_verse", "base_letter_position")),
        "controls": ("creation-account-controls.tsv", ("snapshot", "first", "second", "first_waw", "second_waw",
                     "combined_letters_with_43_occurrences", "shared_two_word_occurrences")),
        "profile": ("sequence-profile.tsv", ("snapshot", "scope", "words_per_sequence", "allow_verse_crossing",
                    "hijr_words", "sad_words", "shared_distinct_sequences", "shared_sequence_occurrences")),
        "phrases": ("shared-sequences.tsv", ("snapshot", "scope", "words_per_sequence", "sequence",
                    "hijr_occurrences", "sad_occurrences", "shared_occurrences")),
    }
    for name, (filename, header) in schemas.items():
        with (FOLDER / filename).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(tables[name])
    audit.save()


if __name__ == "__main__":
    main()
