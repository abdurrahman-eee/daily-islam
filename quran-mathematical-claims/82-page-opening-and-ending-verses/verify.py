"""Compare the actual first and last verses of the Madani mushaf pages."""

import csv
import io
import sys
from bisect import bisect_right
from collections import defaultdict
from contextlib import ExitStack
from itertools import chain, pairwise
from math import comb
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, ordinals, require
from readings import checked_bytes, reading_inputs, tanzil_metadata
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
TARGETS = ((2, 69), (2, 70), (2, 134), (2, 141), (2, 282), (5, 51), (5, 57),
           (55, 16), (55, 40), (55, 67))


def coord(ref):
    return ":".join(map(str, ref))


def joined(values):
    return ", ".join(map(str, values))


def page_edges(refs):
    positions = {ref: index for index, ref in enumerate(refs)}
    starts = tanzil_metadata().findall("pages/page")
    require([int(row.get("index")) for row in starts] == list(range(1, 605)), "Invalid page sequence")
    offsets = [positions[int(row.get("sura")), int(row.get("aya"))] for row in starts]
    require(offsets[0] == 0 and all(a < b for a, b in pairwise(offsets)), "Unordered page starts")
    return [(refs[a], refs[b - 1]) for a, b in pairwise(offsets + [len(refs)])]


def common_prefix(first, second):
    for index, (left, right) in enumerate(zip(first, second)):
        if left != right:
            return index
    return min(len(first), len(second))


def strongest_prefix(audit, writer, source, words, groups, title, expected):
    scored = [(common_prefix(words[a], words[b]), p, q, a, b) for p, q, a, b in groups if a != b]
    strongest = max(record[0] for record in scored)
    summary = []
    for length, page_a, page_b, a, b in scored:
        if length == strongest:
            summary.append(f"{page_a}/{page_b} at {coord(a)} / {coord(b)} ({length})")
        if length > 0:
            writer.writerow((source, title, page_a, page_b, coord(a), coord(b), length,
                             " ".join(words[a][:length])))
    audit.measure(f"{source}: longest {title}", joined(summary), expected)


def check_repeats(audit, writer, source, mode, words, edges):
    first, last = defaultdict(list), defaultdict(list)
    for page, (a, b) in enumerate(edges, 1):
        first[words[a]].append((page, a))
        last[words[b]].append((page, b))
    label = f"{source}, {mode}"
    expected_starts = "2, 50, 411, 415 / 477, 483, 496, 499"
    if mode == "written" and source == "Ḥafṣ Nastaliq transcription":
        expected_starts = "2, 411, 415 / 477, 483, 496, 499"
    for name, groups, expected in (("opening", first, expected_starts),
                                   ("closing", last, "20, 21 / 531, 532, 533")):
        repeated = [(phrase, group) for phrase, group in groups.items() if len(group) > 1]
        for phrase, group in repeated:
            locations = [coord(ref) for ref, value in words.items() if value == phrase]
            writer.writerow((source, mode, name, joined(page for page, _ in group),
                             joined(coord(ref) for _, ref in group), len(phrase), joined(locations),
                             " ".join(phrase)))
        audit.measure(f"{label}: repeated complete {name} verses by page",
                      " / ".join(joined(p for p, _ in group) for _, group in repeated), expected)
    start_to_end = [(phrase, group, last[phrase]) for phrase, group in first.items() if phrase in last]
    audit.measure(f"{label}: full-verse matches between any page opening and any page ending",
                  joined(f"{p}/{q} at {coord(a)} / {coord(b)}" for _, starts, ends in start_to_end
                         for p, a in starts for q, b in ends), "48/48 at 2:282 / 2:282")
    audit.measure(f"{label}: whole-text occurrences of the shared closing verse on pages 20 and 21",
                  joined(coord(ref) for ref, text in words.items() if text == words[2, 134]), "2:134, 2:141")
    audit.measure(f"{label}: whole-text occurrences of the closing refrain on pages 531–533",
                  sum(text == words[55, 16] for text in words.values()), 31)


def check_reading(audit, prefixes, repeats, source, rows, edges, refs):
    words = reading_keys(rows, "letters")
    require(list(words) == refs, f"Verse IDs do not align for {source}")
    lengths = {ref: len(value) for ref, value in words.items()}
    maximum = max(lengths.values())
    audit.measure(f"{source}: the longest verse by written words",
                  joined(coord(ref) for ref, size in lengths.items() if size == maximum), "2:282")
    audit.measure(f"{source}: longest verse and the next distinct length by words",
                  f"{maximum} / {max(size for size in lengths.values() if size < maximum)}",
                  "129 / 88" if source == "Tanzil Simple Plain 1.1" else "128 / 88")
    audit.measure(f"{source}: shared closing verse on pages 20 and 21, written words",
                  lengths[2, 134], 15)
    same_page = [(p, p, a, b) for p, (a, b) in enumerate(edges, 1)]
    turns = [(p, p + 1, a, b) for p, ((_, a), (b, _)) in enumerate(pairwise(edges), 1)]
    width = 6 if source == "Tanzil Simple Plain 1.1" else 5
    strongest_prefix(audit, prefixes, source, words, same_page, "shared opening of distinct verses on the same page",
                     f"117/117 at 5:51 / 5:57 ({width})")
    strongest_prefix(audit, prefixes, source, words, turns, "shared opening across a page turn",
                     "10/11 at 2:69 / 2:70 (7)")
    cow = words[2, 69][:7]
    audit.measure(f"{source}: all verse openings with the seven-word page-turn phrase",
                  joined(coord(ref) for ref, value in words.items() if value[:7] == cow), "2:68, 2:69, 2:70")
    check_repeats(audit, repeats, source, "letters", words, edges)
    check_repeats(audit, repeats, source, "written", reading_keys(rows, "written"), edges)


def source_rows(name, digest):
    data = checked_bytes(FOLDER / "sources" / name, digest).decode("utf-8")
    return csv.DictReader(io.StringIO(data), delimiter="\t")


def check_line_tables(audit):
    records = defaultdict(list)
    for row in source_rows("page-48-line-spans.tsv",
                           "c2cf4f6b49463356a93d86a7e82caca0847a7c5a8ee99586e9cf0cb466432541"):
        require(row["page"] == "48", "Unexpected line table page")
        first, last = [tuple(map(int, row[name].split(":"))) for name in ("first_word", "last_word")]
        require(first[:2] == last[:2] == (2, 282) and last[2] - first[2] + 1 == int(row["words"]),
                "Unexpected QPC line extent")
        require(int(row["line"]) == len(records[row["layout"]]) + 1, "Unordered lines")
        records[row["layout"]].append(range(first[2], last[2] + 1))
    for layout in ("QPC1", "QPC2"):
        audit.measure(f"{layout}: text lines on page 48", len(records[layout]), 15)
        audit.measure(f"{layout}: page 48 consecutive positions of the 128 words of 2:282",
                      list(chain.from_iterable(records[layout])) == list(range(1, 129)), True)


def compare_layouts(audit, writer, refs):
    layouts = defaultdict(list)
    for row in source_rows("indopak-page-starts.tsv",
                           "c7d3cd7f0ed58db4cdcc6bc249d5279dc5445342a15c307eb973ea14f01faa79"):
        starts = layouts[row["layout"]]
        require(int(row["data_page"]) == len(starts) + 1, "Unordered IndoPak pages")
        starts.append(tuple(int(row[k]) for k in ("chapter", "verse", "word_in_verse")))
    require({k: len(v) for k, v in layouts.items()} ==
            {"IndoPak 16-line": 548, "IndoPak 15-line": 610, "IndoPak 13-line": 847}, "Unexpected layout sizes")
    next_verse = dict(pairwise(refs))
    for label, starts in layouts.items():
        require(starts[0] == (1, 1, 1) and all(a < b for a, b in pairwise(starts)), "Unsorted layout")
        debt = ""
        for ref in TARGETS:
            first = bisect_right(starts, (*ref, 1))
            last = bisect_right(starts, (*ref, float("inf")))
            opens = starts[first - 1] == (*ref, 1)
            closes = last < len(starts) and starts[last] == (*next_verse[ref], 1)
            contained = f"{first}–{last}" if first != last else str(first)
            writer.writerow((label, coord(ref), contained, "yes" if opens else "no", "yes" if closes else "no"))
            if ref == (2, 282):
                debt = f"{contained}; entire page: {'yes' if first == last and opens and closes else 'no'}"
        audit.measure(f"{label}: page coverage of the debt verse", debt)


def main():
    refs = list(ordinals("Uthmani"))
    edges = page_edges(refs)
    audit = Audit(__file__)
    audit.measure("Madani: unique page containing a single complete numbered verse",
                  joined(f"{p} at {coord(a)}" for p, (a, b) in enumerate(edges, 1) if a == b), "48 at 2:282")
    audit.measure("Madani: eligible pairs of different pages for matching closing verses", comb(len(edges), 2), 182106)
    check_line_tables(audit)
    files = {
        "edges": ("madani-page-edges.tsv", ("page", "first_verse", "last_verse")),
        "prefixes": ("matching-prefixes.tsv", ("source", "rule", "first_page", "second_page",
                                               "first_verse", "second_verse", "words", "shared_opening")),
        "repeats": ("repeated-edge-verses.tsv", ("source", "mode", "edge", "pages", "edge_verses",
                                                  "words", "all_occurrences", "text")),
        "layouts": ("other-layouts.tsv", ("layout", "verse", "containing_pages",
                                           "first_word_is_page_start", "last_word_is_page_end")),
    }
    with ExitStack() as stack:
        writers = {}
        for key, (name, header) in files.items():
            stream = stack.enter_context((FOLDER / name).open("w", encoding="utf-8", newline=""))
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writers[key] = writer
        writers["edges"].writerows((p, coord(a), coord(b)) for p, (a, b) in enumerate(edges, 1))
        for source, rows in reading_inputs():
            if all(row.hafs_verses == (row.native_verse,) for row in rows):
                check_reading(audit, writers["prefixes"], writers["repeats"], source, rows, edges, refs)
        compare_layouts(audit, writers["layouts"], refs)
    audit.save()


if __name__ == "__main__":
    main()
