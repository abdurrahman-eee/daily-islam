"""Measure repeated narrative openings between repeated closing verses."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, require
from readings import reading_inputs
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
CHAPTER = 26
PARTS = ("Introduction", "Moses", "Abraham", "Noah", "Hūd", "Ṣāliḥ", "Lūṭ", "Shuʿayb")
CLOSINGS = (9, 68, 104, 122, 140, 159, 175, 191)
OPENINGS = (107, 125, 143, 162, 178)


def chapters(keys):
    result = defaultdict(list)
    for (chapter, verse), words in keys.items():
        require(verse == len(result[chapter]) + 1, f"Unexpected verse order at {chapter}:{verse}")
        result[chapter].append(words)
    require(len(result) == 114, "Unexpected chapter coverage")
    return result


def strongest_runs(text, width):
    """Try every repeated whole verse as a closer, and every opening offset."""
    best_size, winners = 1, []
    for chapter, verses in text.items():
        by_closer = defaultdict(list)
        for index, words in enumerate(verses):
            by_closer[words].append(index)
        for closer, endings in by_closer.items():
            if len(endings) < 2:
                continue
            previous, start = {}, 0
            for end in endings:
                current = {}
                for index in range(start, end - width + 1):
                    opening = tuple(verses[index:index + width])
                    signature = (index - start, opening)
                    run = previous.get(signature, ()) + ((start + 1, index + 1, end + 1),)
                    current[signature] = run
                    if len(run) > best_size:
                        best_size, winners = len(run), []
                    if len(run) == best_size and best_size >= 2:
                        winners.append((chapter, closer, opening, run))
                previous, start = current, end + 1
    return best_size if winners else 0, winners


def word_spans(text, patterns):
    lengths = {len(pattern) for pattern in patterns}
    matches = []
    for chapter, verses in text.items():
        positions = [(verse, word, value) for verse, words in enumerate(verses, 1)
                     for word, value in enumerate(words, 1)]
        stream = tuple(value for _, _, value in positions)
        for index in range(len(stream)):
            for length in lengths:
                phrase = stream[index:index + length]
                if phrase in patterns:
                    matches.append((chapter, *positions[index][:2], *positions[index + length - 1][:2]))
    return matches


def numbers(values):
    return ", ".join(map(str, values))


def inspect_text(audit, scans, sections, source, mode, keys, references):
    text = chapters(keys)
    label = f"{source}, {mode}"
    native_for = {v: n for (c, n), refs in references.items() if c == CHAPTER for v in refs}
    native_ends = tuple(native_for[v] for v in CLOSINGS)
    native_starts = tuple(native_for[v] for v in OPENINGS)
    chapter = text[CHAPTER]
    closer = chapter[native_ends[0] - 1]
    closings = tuple((c, v) for (c, v), words in keys.items() if words == closer)
    audit.measure(f"{label}: all occurrences of the complete closing verse",
                  numbers(f"{c}:{v}" for c, v in closings), numbers(f"26:{v}" for v in native_ends))

    speech = tuple(chain.from_iterable(chapter[native_starts[0] - 1:native_starts[0] + 2]))
    speech_hits = word_spans(text, {speech})
    audit.measure(f"{label}: shared speech length in written words", len(speech), 18)
    audit.measure(f"{label}: starts of the shared speech across the entire text",
                  numbers(f"{c}:{start}:{word}" for c, start, word, _, _ in speech_hits),
                  numbers(f"26:{v}:1" for v in native_starts))

    closing_phrases = [chapter[end - 2][-8:] + chapter[end - 1] for end in native_ends]
    phrase_counts = Counter(closing_phrases)
    full_closing_hits = word_spans(text, phrase_counts)
    audit.measure(f"{label}: lengths and counts of closing sequence spellings",
                  numbers(sorted((f"{len(p)} words × {n}" for p, n in phrase_counts.items()), reverse=True)),
                  "13 words × 6, 13 words × 2" if source == "Warsh" else "13 words × 8")
    audit.measure(f"{label}: matched full closing spans across the entire text",
                  numbers(f"{c}:{end}" for c, _, _, end, _ in full_closing_hits),
                  numbers(f"26:{v}" for v in native_ends))

    from_verse = 1
    for part, end, canon_end, phrase in zip(PARTS, native_ends, CLOSINGS, closing_phrases, strict=True):
        speech_ranges = [(first, last) for c, first, _, last, _ in speech_hits
                         if c == CHAPTER and from_verse <= first <= last <= end]
        sections.writerow((source, mode, part, from_verse, end, canon_end,
                           numbers(first for first, _ in speech_ranges),
                           numbers(last for _, last in speech_ranges), len(chapter[end - 2]) - 7,
                           " ".join(speech) if speech_ranges else "", " ".join(phrase)))
        from_verse = end + 1

    for width in range(1, 5):
        length, winners = strongest_runs(text, width)
        audit.measure(f"{label}: longest run at width {width}", length, 5 if width <= 3 else 0)
        if width == 3:
            spans = [(c, tuple(v for _, v, _ in run), tuple(e for _, _, e in run))
                     for c, _, _, run in winners]
            audit.measure(f"{label}: width-three winners with their opening and closing verses",
                          str(spans), str([(CHAPTER, native_starts, native_ends[3:])]))
        for chapter_number, closing, opening, run in winners:
            scans.writerow((source, mode, width, chapter_number, run[0][1] - run[0][0] + 1,
                            numbers(s for s, _, _ in run), numbers(o for _, o, _ in run),
                            numbers(e for _, _, e in run), " ".join(closing),
                            " / ".join(" ".join(verse) for verse in opening), length))
        if not winners:
            scans.writerow((source, mode, width, "", "", "", "", "", "", "", 0))


def corpus_keys():
    forms = {entry.ref: entry.form for entry in annotations()}
    require(len(forms) == 77429, "Missing Corpus word positions")
    keys = defaultdict(list)
    for (chapter, verse, position), form in forms.items():
        words = keys[chapter, verse]
        require(position == len(words) + 1, f"Unexpected Corpus word order at {chapter}:{verse}:{position}")
        words.append(form)
    return {ref: tuple(words) for ref, words in keys.items()}


def main():
    audit = Audit(__file__)
    with (
        (FOLDER / "structure-scans.tsv").open("w", encoding="utf-8", newline="") as scan_stream,
        (FOLDER / "narrative-sections.tsv").open("w", encoding="utf-8", newline="") as section_stream,
    ):
        scans = csv.writer(scan_stream, delimiter="\t", lineterminator="\n")
        sections = csv.writer(section_stream, delimiter="\t", lineterminator="\n")
        scans.writerow(("source", "mode", "opening_verses", "chapter",
                        "opening_position_in_section", "section_starts", "opening_starts", "section_ends",
                        "closing_verse", "opening_block", "consecutive_sections"))
        sections.writerow(("source", "mode", "section", "native_first_verse", "native_last_verse",
                           "hafs_last_verse", "native_speech_start", "native_speech_end",
                           "first_word_of_closing_phrase_in_penultimate_verse", "speech", "closing_phrase"))
        for source, rows in reading_inputs():
            mapping = {(row.chapter, row.native_verse): row.hafs_verses for row in rows}
            for mode in ("letters", "written"):
                inspect_text(audit, scans, sections, source, mode, reading_keys(rows, mode), mapping)
        corpus = corpus_keys()
        inspect_text(audit, scans, sections, "Corpus v0.4", "raw Buckwalter", corpus,
                     {(chapter, verse): (verse,) for chapter, verse in corpus})
    audit.save()


if __name__ == "__main__":
    main()
