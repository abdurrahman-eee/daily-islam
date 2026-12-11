"""Measure the ordered condition clauses and answer openings in chapters 81 and 82."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, SOURCES, annotations, require
from readings import reading_inputs
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
ALIFS = str.maketrans("أإآ", "ااا")
MARKERS = {"اذا", "واذا", "فاذا"}
RESULT = ("علمت", "نفس", "ما")
PASSAGES = {81: 14, 82: 5}


def joined(items):
    return ", ".join(map(str, items))


def position(chapter, first, last):
    return f"{chapter}:{first}–{last}"


def series(chapters, gap):
    """Find maximal chains of markers, with at most gap verses between neighbors."""
    spans = []
    for chapter, verses in chapters.items():
        current = []
        for verse in verses:
            if current and verse - current[-1] > gap + 1:
                spans.append((chapter, tuple(current)))
                current = []
            current.append(verse)
        if current:
            spans.append((chapter, tuple(current)))
    return spans


def check_runs(audit, writer, source, runs, rule, expected_winner, expected_second):
    lengths = sorted({len(verses) for _, verses in runs}, reverse=True)
    maximum, runner_up = lengths[:2]
    top = [(c, verses) for c, verses in runs if len(verses) == maximum]
    next_spans = [(c, verses) for c, verses in runs if len(verses) == runner_up]
    for chapter, verses in runs:
        if len(verses) >= 3:
            writer.writerow((source, rule, chapter, verses[0], verses[-1], joined(verses), len(verses)))
    audit.measure(f"{source}: longest {rule}",
                  joined(position(c, vs[0], vs[-1]) for c, vs in top) + f" ({maximum})", expected_winner)
    audit.measure(f"{source}: next distinct length for {rule}",
                  joined(position(c, vs[0], vs[-1]) for c, vs in next_spans) + f" ({runner_up})",
                  expected_second)


def check_reading(audit, run_rows, passage_rows, source, rows):
    keys = reading_keys(rows, "letters")
    marked = reading_keys(rows, "written")
    three = defaultdict(list)
    starts = defaultdict(list)
    results = []
    counts = defaultdict(list)
    for row in rows:
        chapter, verse = row.chapter, row.native_verse
        words = keys[chapter, verse]
        normal = tuple(word.translate(ALIFS) for word in words)
        if len(words) == 3:
            three[chapter].append(verse)
        marker = normal[0] in MARKERS
        if marker:
            starts[chapter].append(verse)
        for start in range(len(words) - 2):
            if normal[start:start + 3] == RESULT:
                results.append(f"{chapter}:{verse}:{start + 1}")
        if chapter in PASSAGES and any(v <= PASSAGES[chapter] for v in row.hafs_verses):
            counts[chapter].append(len(words))
            passage_rows.writerow((source, chapter, verse, joined(row.hafs_verses), int(marker),
                                   len(words), " ".join(marked[chapter, verse])))

    audit.measure(f"{source}: all three-word answer openings", joined(results), "81:14:1, 82:5:1")
    for chapter, end in PASSAGES.items():
        width = 4 if chapter == 81 else 5
        audit.measure(f"{source}: written word count by verse through the answer in chapter {chapter}",
                      joined(counts[chapter]), joined([3] * (end - 1) + [width]))
        audit.measure(f"{source}: total words through the answer in chapter {chapter}",
                      sum(counts[chapter]), 43 if chapter == 81 else 17)
    audit.measure(f"{source}: conditions before each answer",
                  joined(sum(v < end for v in starts[chapter]) for chapter, end in PASSAGES.items()), "12, 4")

    check_runs(audit, run_rows, source, series(three, 0), "three-word verse series",
               "81:1–13 (13)", "77:6–12, 91:2–8 (7)")
    check_runs(audit, run_rows, source, series(starts, 0), "idha-opening series, no intervening verse",
               "81:1–8 (8)", "77:8–11, 81:10–13, 82:1–4 (4)")
    check_runs(audit, run_rows, source, series(starts, 1), "idha-opening series, at most one intervening verse",
               "81:1–13 (12)", "77:8–11, 82:1–4 (4)")


def check_corpus(audit, writer, run_rows):
    verses = defaultdict(list)
    entries = annotations()
    require(len({row.ref for row in entries}) == 77429, "Missing Corpus word positions")
    for row in entries:
        verses[row.chapter, row.verse].append(row)
    three = defaultdict(list)
    frames = Counter()
    passive = Counter()
    answer_refs = []
    for (chapter, verse), stems in verses.items():
        if [(row.word, row.lemma, row.tag) for row in stems[:3]] == [
            (1, "Ealima", "V"), (2, "nafos", "N"), (3, "maA", "REL"),
        ]:
            answer_refs.append(f"{chapter}:{verse}:1")
        if {row.word for row in stems} == {1, 2, 3}:
            three[chapter].append(verse)
        if [row.word for row in stems] != [1, 2, 3]:
            continue
        marker, noun, verb = stems
        if (marker.lemma == "<i*aA" and marker.tag == "T" and noun.tag in {"N", "PN"}
                and noun.definite and "NOM" in noun.features
                and verb.tag == "V" and {"3FS", "PERF"} <= verb.features):
            frames[chapter] += 1
            voice = "PASS" if "PASS" in verb.features else "unmarked"
            if voice == "PASS":
                passive[chapter] += 1
            writer.writerow((chapter, verse, marker.form, noun.form, noun.tag, verb.form,
                             voice, "+".join(sorted(verb.features))))

    audit.measure("Corpus v0.4: three-word condition clauses by chapter",
                  joined(f"{c}:{n}" for c, n in frames.items()), "77:4, 81:12, 82:4, 84:2")
    audit.measure("Corpus v0.4: three-word condition clauses in the whole Quran", frames.total(), 22)
    audit.measure("Corpus v0.4: passive verbs in the opening clauses of chapters 81 and 82",
                  joined(passive[c] for c in PASSAGES), "11, 2")
    audit.measure("Corpus v0.4: opening answer by lemma and part of speech",
                  joined(answer_refs), "81:14:1, 82:5:1")
    check_runs(audit, run_rows, "Corpus v0.4", series(three, 0), "three-word verse series",
               "81:1–13 (13)", "77:6–12, 91:2–8 (7)")

    segments = Counter()
    path = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith(("(81:", "(82:")):
                chapter, verse, _, _ = map(int, line.split("\t", 1)[0][1:-1].split(":"))
                if verse <= PASSAGES[chapter]:
                    segments[chapter] += 1
    audit.measure("Corpus v0.4: segments through the two answers", joined(segments[c] for c in PASSAGES), "67, 25")


def main():
    audit = Audit(__file__)
    with (
        (FOLDER / "runs.tsv").open("w", encoding="utf-8", newline="") as run_stream,
        (FOLDER / "passages.tsv").open("w", encoding="utf-8", newline="") as passage_stream,
        (FOLDER / "corpus-conditions.tsv").open("w", encoding="utf-8", newline="") as corpus_stream,
    ):
        run_rows = csv.writer(run_stream, delimiter="\t", lineterminator="\n")
        passage_rows = csv.writer(passage_stream, delimiter="\t", lineterminator="\n")
        corpus_rows = csv.writer(corpus_stream, delimiter="\t", lineterminator="\n")
        run_rows.writerow(("source", "rule", "chapter", "first_native_verse", "last_native_verse",
                           "native_verses", "matched_verse_count"))
        passage_rows.writerow(("source", "chapter", "native_verse", "hafs_verses",
                               "begins_with_idha", "written_words", "arabic"))
        corpus_rows.writerow(("chapter", "verse", "marker", "definite_nominative_noun",
                              "noun_tag", "verb", "corpus_voice", "verb_features"))
        for source, rows in reading_inputs():
            check_reading(audit, run_rows, passage_rows, source, rows)
        check_corpus(audit, corpus_rows, run_rows)
    audit.save()


if __name__ == "__main__":
    main()
