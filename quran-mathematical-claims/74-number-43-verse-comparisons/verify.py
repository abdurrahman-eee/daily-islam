"""Test number 43 using the same full-verse matching rule as audit 73."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import combinations
from math import comb, isqrt
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, abjad, find, letters, require
from readings import reading_inputs, tanzil_metadata
from verse_pairs import matching_edges, reading_keys

FOLDER = Path(__file__).resolve().parent
NUMBER = 43
PAIR = (15, 38)
INITIALS = {"الم", "حم", "طسم"}


def citation(ref):
    return f"{ref[0]}:{ref[1]}"


def listing(values):
    return ", ".join(map(str, values)) or "none"


def analyze(audit, offsets, hits, source, verses, mode):
    keys = reading_keys(verses, mode)
    originals = {(row.chapter, row.native_verse): row for row in verses}
    ordinal = {ref: i for i, ref in enumerate(sorted(keys), 1)}
    pairs = matching_edges(keys)
    by_difference = defaultdict(list)
    for (a, b), matches in pairs.items():
        for v, w in matches:
            by_difference[w - v].append(((a, v), (b, w)))

    # Independently count matches at the same verse number by group sizes.
    same_number_groups = Counter((verse, key) for (_, verse), key in keys.items())
    zero = sum(comb(size, 2) for size in same_number_groups.values())
    require(zero == len(by_difference[0]), f"Same-number counting methods disagree for {source}")
    for delta, matches in sorted(by_difference.items()):
        groups = Counter((left[0], right[0]) for left, right in matches)
        offsets.writerow((source, mode, delta, len(matches), len(groups), max(groups.values(), default=0)))

    exact = pairs[PAIR]
    differences = {w - v for v, w in exact}
    require(len(differences) == 1, f"Chapter 15/38 offset varies in {source}")
    delta = next(iter(differences))
    start_v, start_w = exact[0]
    relative = tuple(v - start_v for v, _ in exact)
    require(relative == tuple(w - start_w for _, w in exact), f"Relative spacing differs in {source}")
    highest = max(len(matches) for value, matches in by_difference.items() if value)
    rank_winners = sorted(value for value, matches in by_difference.items() if value and len(matches) == highest)
    global_gap = {ordinal[38, w] - ordinal[15, v] for v, w in exact}
    same_chapter = defaultdict(list)
    for (chapter, verse), key in sorted(keys.items()):
        same_chapter[chapter, key].append(verse)
    within = [((c, v), (c, w)) for (c, _), positions in same_chapter.items()
              for v, w in combinations(positions, 2) if w - v == NUMBER]
    chapter_distance = [((a, v), (b, w)) for (a, b), matches in pairs.items() if b - a == NUMBER for v, w in matches]
    surah43 = [((a, v), (b, w)) for (a, b), matches in pairs.items() if NUMBER in (a, b) for v, w in matches]
    initials = Counter(" ".join(letters(word) for word in keys[left])
                       for left, _ in by_difference[0] if left[1] == 1)
    standard = all(row.hafs_verses == (row.native_verse,) for row in verses)
    tag = f"{source}, {mode}"
    audit.measure(f"{tag}: relative positions of matches in each of chapters 15 and 38", listing(relative),
                  "0, 1, 5, 7, 8, 9, 11")
    audit.measure(f"{tag}: native offset in chapters 15 and 38", delta, NUMBER if standard else 42)
    audit.measure(f"{tag}: whole-Quran ordinal gap for the same seven matches", listing(sorted(global_gap)),
                  "2211" if standard else "2199")
    audit.measure(f"{tag}: most frequent nonzero signed offset and number of matches",
                  f"{listing(rank_winners)} / {highest}", f"{delta} / 7")
    audit.measure(f"{tag}: matching pairs at +43", len(by_difference[NUMBER]), 7 if standard else 0)
    audit.measure(f"{tag}: matching pairs at −43", len(by_difference[-NUMBER]))
    expected_zero = (43 if standard else 6) if mode == "letters" else None
    audit.measure(f"{tag}: pairs equal at the same native verse number", zero, expected_zero)
    audit.measure(f"{tag}: same-number pairs from initial sequences",
                  listing(f"{key} × {initials[key]}" for key in sorted(INITIALS)))
    audit.measure(f"{tag}: identical verses 43 positions apart within one chapter", len(within))
    audit.measure(f"{tag}: identical verses in chapters whose chapter numbers differ by 43", len(chapter_distance))
    audit.measure(f"{tag}: all cross-chapter matches involving chapter 43", len(surah43))
    audit.measure(f"{tag}: complete verse matches of chapter 43 with chapters 15 or 38",
                  sum(len(pairs.get((c, NUMBER), ())) for c in PAIR), 0)
    audit.measure(f"{tag}: verse 43 exists in this many chapters", sum(v == NUMBER for _, v in keys), 54)
    audit.measure(f"{tag}: chapter 43 verse count", sum(c == NUMBER for c, _ in keys), 89)
    audit.measure(f"{tag}: 43:43 space-delimited words", len(keys[NUMBER, NUMBER]), 8 if standard else 6)
    aligned_to_43 = [row.native_verse for row in verses if row.chapter == NUMBER and NUMBER in row.hafs_verses]
    audit.measure(f"{tag}: native verse mapped to Ḥafṣ 43:43", listing(aligned_to_43), "43" if standard else "42")

    for category, matches in (("same verse number", by_difference[0]), ("offset +43", by_difference[NUMBER]),
                              ("offset −43", by_difference[-NUMBER]), ("within a chapter, gap 43", within),
                              ("chapter IDs differ by 43", chapter_distance), ("chapter 43", surah43)):
        for left, right in sorted(matches):
            hits.writerow((source, mode, category, citation(left), citation(right),
                           listing(originals[left].hafs_verses), listing(originals[right].hafs_verses),
                           originals[left].text, originals[right].text))


def straight_path(audit):
    words = defaultdict(lambda: defaultdict(list))
    for row in find("Sira`T", "m~usotaqiym"):
        words[row.chapter, row.verse][row.lemma].append(row.word)
    with (FOLDER / "straight-path-phrase.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("hafs_verse", "path_word", "straight_word", "word_position_difference"))
        for difference, expected in ((1, 31), (2, 2)):
            found = [(ref, a, b) for ref, by_lemma in sorted(words.items())
                     for a in by_lemma["Sira`T"] for b in by_lemma["m~usotaqiym"] if b - a == difference]
            audit.measure(f"Corpus: ordered path/straight lemmas at word distance {difference}", len(found), expected)
            for ref, a, b in found:
                writer.writerow((citation(ref), a, b, difference))


def main():
    audit = Audit(__file__)
    metadata = tanzil_metadata()
    sura = next(row for row in metadata.findall("suras/sura") if row.attrib["index"] == str(NUMBER))
    prime_rank = sum(all(n % d for d in range(2, isqrt(n) + 1)) for n in range(2, NUMBER + 1))
    audit.measure("43 is this prime in ascending order", prime_rank, 14)
    audit.measure("Tanzil chapter 43 title", sura.attrib["name"], "الزخرف")
    audit.measure("Eastern Abjad of the Tanzil title الزخرف", abjad(sura.attrib["name"]))
    audit.measure("Corpus: named Iblīs occurrences in chapter 43",
                  sum(row.chapter == NUMBER for row in find("<iboliys")), 0)
    straight_path(audit)
    with (
        (FOLDER / "offset-profile.tsv").open("w", encoding="utf-8", newline="") as profile,
        (FOLDER / "selected-matches.tsv").open("w", encoding="utf-8", newline="") as evidence,
    ):
        offsets = csv.writer(profile, delimiter="\t", lineterminator="\n")
        offsets.writerow(("source", "mode", "signed_native_offset", "match_count", "chapter_pairs", "max_in_one_pair"))
        hits = csv.writer(evidence, delimiter="\t", lineterminator="\n")
        hits.writerow(("source", "mode", "category", "first_native", "second_native", "first_hafs_mapping",
                       "second_hafs_mapping", "first_verse_text", "second_verse_text"))
        for source, verses in reading_inputs():
            for mode in ("letters", "written"):
                analyze(audit, offsets, hits, source, verses, mode)
    audit.save()


if __name__ == "__main__":
    main()
