"""Trace the Al-Ḥijr–Ṣād offset through chapter lengths and narrative anchors."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import product, takewhile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, abjad, annotations, letters, require
from readings import reading_inputs, tanzil_metadata
from verse_pairs import matching_edges, reading_keys

FOLDER = Path(__file__).resolve().parent
ACCOUNTS = {2: (30, 39), 7: (11, 27), 15: (28, 44), 17: (61, 65), 18: (50, 50),
            20: (115, 123), 38: (71, 85)}


def listing(items):
    return ", ".join(map(str, items)) or "none"


def ref(c, v):
    return f"{c}:{v}"


def report_cuts(writer, source, mode, edges, lengths):
    results = defaultdict(list)
    for (a, b), matches in sorted(edges.items()):
        for v, w in matches:
            for tail, t, head, h in ((a, v, b, w), (b, w, a, v)):
                for keep_tail, keep_prefix in product((0, 1), repeat=2):
                    tail_count = lengths[tail] - t + keep_tail
                    prefix_count = h - 1 + keep_prefix
                    if tail_count == prefix_count:
                        order = "canonical" if tail < head else "reversed"
                        results[order, keep_tail, keep_prefix].append(f"{ref(tail, t)} / {ref(head, h)}")
                        writer.writerow((source, mode, order, keep_tail, keep_prefix,
                                         ref(tail, t), ref(head, h), tail_count))
    return results


def report_half_rule(writer, source, mode, edges, lengths):
    results = Counter()
    for (a, b), matches in sorted(edges.items()):
        for v, w in matches:
            for first, x, second, y in ((a, v, b, w), (b, w, a, v)):
                count = lengths[second]
                if count % 2 == 0 and y > count // 2 and y - count // 2 == x - 1:
                    results[first, second] += 1
                    order = "canonical" if first < second else "reversed"
                    writer.writerow((source, mode, order, ref(first, x), ref(second, y), count, y - x))
    return results


def episode_matches(writer, source, mode, verses, edges):
    locations = set()
    for row in verses:
        if row.chapter in ACCOUNTS:
            start, end = ACCOUNTS[row.chapter]
            if any(start <= v <= end for v in row.hafs_verses):
                locations.add((row.chapter, row.native_verse))
    found = []
    for (a, b), matches in sorted(edges.items()):
        for v, w in matches:
            if (a, v) in locations and (b, w) in locations:
                found.append((a, b))
                writer.writerow((source, mode, ref(a, v), ref(b, w)))
    return found


def analyze(audit, cuts, half, story, source, verses, mode):
    keys = reading_keys(verses, mode)
    base = reading_keys(verses, "letters") if mode == "written" else keys
    metadata = {(row.chapter, row.native_verse): row for row in verses}
    lengths = Counter(c for c, _ in keys)
    edges = matching_edges(keys)
    first, last = min(edges[15, 38]), max(edges[15, 38])
    x, y = first
    left, right = lengths[15], lengths[38]
    standard = metadata[38, y].hafs_verses == (y,)
    bisection = right // 2
    observed = {(i - 1, j - bisection) for i, j in edges[15, 38]}
    equal_positions = sum(i == j for i, j in observed)
    tag = f"{source}, {mode}"
    audit.measure(f"{tag}: chapter lengths 15 and 38", f"{left} / {right}", "99 / 88" if standard else "99 / 86")
    audit.measure(f"{tag}: verses preceding the first matched verses", f"{x - 1} / {y - 1}",
                  "28 / 71" if standard else "28 / 70")
    audit.measure(f"{tag}: offsets in verses, space-delimited words, and base letters before the first match",
                  before_differences(base, x, y))
    audit.measure(f"{tag}: positions matched after subtracting chapter 38 midpoint and one from chapter 15",
                  equal_positions, 7)
    audit.measure(f"{tag}: exact match offset and half of chapter 38 minus one", f"{y - x} / {bisection - 1}",
                  "43 / 43" if standard else "42 / 42")
    audit.measure(f"{tag}: numbered tail of chapter 15 from first match and numbered prefix of chapter 38",
                  f"{left - x + 1} / {y - 1}", "71 / 71" if standard else "71 / 70")
    audit.measure(f"{tag}: verses after the last matched pair", f"{left - last[0]} / {right - last[1]}",
                  "59 / 5" if standard else "59 / 4")
    merges = [row for row in verses if row.chapter == 38 and len(row.hafs_verses) > 1]
    audit.measure(f"{tag}: native chapter 38 verses mapping to multiple Hafs numbers",
                  listing(f"{r.native_verse}→{'/'.join(map(str, r.hafs_verses))}" for r in merges),
                  "none" if standard else "1→1/2, 83→84/85")

    cut_results = report_cuts(cuts, source, mode, edges, lengths)
    audit.measure(f"{tag}: all canonical balanced cuts with the matching verse included in the tail only",
                  listing(cut_results["canonical", 1, 0]), "15:29 / 38:72" if standard else "none")
    groups = report_half_rule(half, source, mode, edges, lengths)
    audit.measure(f"{tag}: chapter pairs with at least two full-verse matches at the half-length offset",
                  listing(f"{a}/{b}" for (a, b), n in sorted(groups.items()) if n >= 2), "15/38")
    audit.measure(f"{tag}: most half-length-offset matches outside 15/38", max(n for p, n in groups.items() if p != (15, 38)), 1)
    found = episode_matches(story, source, mode, verses, edges)
    audit.measure(f"{tag}: exact cross-account verse matches in seven creation and prostration passages",
                  f"{len(found)} in {listing(f'{a}/{b}' for a, b in sorted(set(found)))}", "7 in 15/38")


def before_differences(base, x, y):
    first = [word for v in range(1, x) for word in base[15, v]]
    second = [word for v in range(1, y) for word in base[38, v]]
    return f"{y - x} / {len(second) - len(first)} / {sum(map(len, second)) - sum(map(len, first))}"


def audit_intro(audit):
    grouped = defaultdict(lambda: defaultdict(list))
    for row in annotations():
        grouped[row.ref[:2]][row.word].append((row.lemma or row.form, row.tag))
    keys = {coord: tuple(tuple(stems) for _, stems in sorted(words.items())) for coord, words in grouped.items()}
    lead = tuple(x for x, _ in takewhile(lambda xy: xy[0] == xy[1], zip(keys[15, 28], keys[38, 71])))
    audit.measure("Corpus: common introductory lemma-and-tag prefix at 15:28 and 38:71", len(lead), 8)
    occurrences = [ref(*coord) for coord, sequence in sorted(keys.items()) if sequence[:len(lead)] == lead]
    audit.measure("Corpus: complete list of verses starting with that introductory sequence", listing(occurrences), "15:28, 38:71")
    with (FOLDER / "corpus-episode-slots.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("hijr_hafs", "sad_hafs", "shared_stem_prefix_words", "shared_stem_suffix_words",
                         "hijr_word_count", "sad_word_count", "full_stem_signature_equal"))
        for a in range(28, 41):
            b = a + 43
            left, right = keys[15, a], keys[38, b]
            prefix = sum(1 for _ in takewhile(lambda xy: xy[0] == xy[1], zip(left, right)))
            suffix = sum(1 for _ in takewhile(lambda xy: xy[0] == xy[1], zip(reversed(left), reversed(right))))
            writer.writerow((ref(15, a), ref(38, b), prefix, suffix, len(left), len(right), left == right))


def main():
    audit = Audit(__file__)
    titles = {int(row.attrib["index"]): row.attrib["name"] for row in tanzil_metadata().findall("suras/sura")}
    audit.measure("Difference between chapter numbers 38 and 15", 38 - 15)
    audit.measure("Eastern Abjad values of the two titles in Tanzil metadata",
                  f"{abjad(titles[15])} / {abjad(titles[38])}")
    audit_intro(audit)
    with (
        (FOLDER / "balanced-cuts.tsv").open("w", encoding="utf-8", newline="") as cut_stream,
        (FOLDER / "half-length-offsets.tsv").open("w", encoding="utf-8", newline="") as half_stream,
        (FOLDER / "creation-account-matches.tsv").open("w", encoding="utf-8", newline="") as story_stream,
    ):
        cuts = csv.writer(cut_stream, delimiter="\t", lineterminator="\n")
        half = csv.writer(half_stream, delimiter="\t", lineterminator="\n")
        story = csv.writer(story_stream, delimiter="\t", lineterminator="\n")
        cuts.writerow(("source", "mode", "chapter_order", "include_tail_match", "include_prefix_match",
                       "tail_chapter_match", "prefix_chapter_match", "equal_verse_count"))
        half.writerow(("source", "mode", "chapter_order", "first_match", "second_match",
                       "second_chapter_verse_count", "verse_offset"))
        story.writerow(("source", "mode", "first_native_reference", "second_native_reference"))
        for source, verses in reading_inputs():
            for mode in ("letters", "written"):
                analyze(audit, cuts, half, story, source, verses, mode)
    audit.save()


if __name__ == "__main__":
    main()
