"""Compare every distinct chapter pair by verse order, spacing, and grammar."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, annotations, require, scripture, tokens
from readings import ReadingVerse, reading_inputs

FOLDER = Path(__file__).resolve().parent
BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
SURAS = tuple(range(1, 115))
EXACT = ((29, 72), (30, 73), (34, 77), (36, 79), (37, 80), (38, 81), (40, 83))
LEMMA_EXTRA = (35, 78)


@dataclass(frozen=True)
class Chain:
    pairs: tuple[tuple[int, int], ...]
    ways: int


def longest_chain(edges, direction):
    """Longest path through matching verse pairs, counting coordinate paths."""
    finished = {}
    for left, right in edges:
        previous = [path for (earlier, other), path in finished.items()
                    if earlier < left and direction * other < direction * right]
        best_size = max((len(path.pairs) for path in previous), default=0)
        best = [path for path in previous if len(path.pairs) == best_size]
        witness = min((path.pairs for path in best), default=())
        finished[left, right] = Chain((*witness, (left, right)), sum(path.ways for path in best) or 1)
    size = max((len(path.pairs) for path in finished.values()), default=0)
    best = [path for path in finished.values() if len(path.pairs) == size]
    return Chain(min((path.pairs for path in best), default=()), sum(path.ways for path in best) or 1)


def lcs_length(left, right):
    """Independent prefix recurrence for the longest common subsequence length."""
    row = [0] * (len(right) + 1)
    for a in left:
        corner = 0
        for column, b in enumerate(right, 1):
            above = row[column]
            row[column] = corner + 1 if a == b else max(above, row[column - 1])
            corner = above
    return row[-1]


def matching_edges(keys):
    occurrences = defaultdict(list)
    for (c, v), key in sorted(keys.items()):
        occurrences[key].append((c, v))
    edges = defaultdict(list)
    for refs in occurrences.values():
        for (a, v), (b, w) in combinations(refs, 2):
            if a != b:
                edges[a, b].append((v, w))
    return {pair: sorted(matches) for pair, matches in edges.items()}


def reading_keys(rows, mode):
    keys = {}
    for row in rows:
        words = tuple(tokens(row.text, mode=mode))
        if row.chapter != 1 and row.native_verse == 1 and tuple(tokens(row.text)[:4]) == BASMALA:
            words = words[4:]
        require(words, f"Empty numbered verse {row.chapter}:{row.native_verse}")
        keys[row.chapter, row.native_verse] = words
    return keys


def grammar_inputs():
    grouped = defaultdict(lambda: defaultdict(list))
    for row in annotations():
        grouped[row.ref[:2]][row.word].append(row)
    require(len(grouped) == 6236 and sum(map(len, grouped.values())) == 77429,
            "Incomplete Corpus word coverage")
    return grouped


def corpus_keys(grouped, signature):
    return {ref: tuple(tuple(signature(row) for row in stems) for _, stems in sorted(words.items()))
            for ref, words in grouped.items()}


def numbers(values):
    return ", ".join(map(str, values)) or "none"


def pairs_text(pairs):
    return ", ".join(f"{a}/{b}" for a, b in pairs) or "none"


def score_tables(keys, match_table):
    chapters = defaultdict(list)
    for (c, _), key in sorted(keys.items()):
        chapters[c].append(key)
    require(tuple(chapters) == SURAS, "Incomplete chapter list")
    key_sets = {c: set(values) for c, values in chapters.items()}
    for a, b in combinations(SURAS, 2):
        edges = match_table.get((a, b), ())
        common = key_sets[a] & key_sets[b]
        require(bool(common) == bool(edges), f"Pair index disagrees with set intersection for {a}/{b}")
        if not edges:
            continue
        forward = longest_chain(edges, 1)
        reverse = longest_chain(edges, -1)
        require(len(forward.pairs) == lcs_length(chapters[a], chapters[b]), f"Forward solvers disagree for {a}/{b}")
        require(len(reverse.pairs) == lcs_length(chapters[a], chapters[b][::-1]), f"Reverse solvers disagree for {a}/{b}")
        yield (a, b), forward, reverse, Counter(w - v for v, w in edges), Counter(w + v for v, w in edges)


def hafs_pairs(chain, rows, pair):
    a, b = pair
    mapped = []
    for v, w in chain.pairs:
        left, right = rows[a, v].hafs_verses, rows[b, w].hafs_verses
        require(len(left) == len(right) == 1, f"Top alignment has an ambiguous mapping at {a}:{v}/{b}:{w}")
        mapped.append((left[0], right[0]))
    return tuple(mapped)


def analyze(audit, score_writer, hit_writer, source, mode, keys, verses, extra, next_expected):
    reference = {(row.chapter, row.native_verse): row for row in verses}
    match_table = matching_edges(keys)
    scores = list(score_tables(keys, match_table))
    for (a, b), forward, reverse, offsets, reflection_sums in scores:
        offset_maximum = max(offsets.values())
        score_writer.writerow((source, mode, a, b, sum(offsets.values()),
                               len(forward.pairs), forward.ways, pairs_text(forward.pairs),
                               len(reverse.pairs), reverse.ways, pairs_text(reverse.pairs),
                               offset_maximum, numbers(x for x in sorted(offsets) if offsets[x] == offset_maximum),
                               max(reflection_sums.values())))

    maximum = max(len(forward.pairs) for _, forward, _, _, _ in scores)
    winners = [(pair, forward, offsets) for pair, forward, _, offsets, _ in scores
               if len(forward.pairs) == maximum]
    tag = f"{source}, {mode}"
    audit.measure(f"{tag}: chapter pairs with at least one match", len(scores))
    expected = tuple(sorted((*EXACT, LEMMA_EXTRA))) if extra else EXACT
    audit.measure(f"{tag}: forward maximum and winning chapter pairs",
                  f"{maximum} at {pairs_text(pair for pair, _, _ in winners)}", f"{len(expected)} at 15/38")
    audit.measure(f"{tag}: largest forward score outside chapters 15 and 38",
                  max(len(path.pairs) for pair, path, _, _, _ in scores if pair != (15, 38)), next_expected)
    offset_maximum = max(max(offsets.values()) for _, _, _, offsets, _ in scores)
    audit.measure(f"{tag}: maximum matches at one fixed difference", offset_maximum, len(expected))
    backward = max(len(reverse.pairs) for _, _, reverse, _, _ in scores)
    audit.measure(f"{tag}: reverse maximum and winning chapter pairs",
                  f"{backward} at {pairs_text(pair for pair, _, path, _, _ in scores if len(path.pairs) == backward)}")
    reflection_maximum = max(max(reflection_sums.values()) for _, _, _, _, reflection_sums in scores)
    audit.measure(f"{tag}: maximum matches at one fixed reflection sum", reflection_maximum, 1)

    for (a, b), path, offsets in winners:
        aligned = hafs_pairs(path, reference, (a, b))
        audit.measure(f"{tag}: optimal coordinate paths for {a}/{b}", path.ways, 1)
        audit.measure(f"{tag}: all match cells occupy one offset", len(offsets), 1)
        audit.measure(f"{tag}: native verse-number offset", numbers(sorted(offsets)))
        audit.measure(f"{tag}: best forward alignment in Ḥafṣ coordinates", pairs_text(aligned), pairs_text(expected))
        for (v, w), (hv, hw) in zip(path.pairs, aligned, strict=True):
            hit_writer.writerow((source, mode, f"{a}:{v}", f"{b}:{w}", f"{a}:{hv}", f"{b}:{hw}",
                                 w - v, reference[a, v].text, reference[b, w].text))


def write_morphology(grouped):
    """Expose the annotation fields for the extra grammatical match."""
    verses = scripture("Uthmani")
    with (FOLDER / "grammar-pair.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("reference", "word", "written_word", "stem_lemma", "tag", "features",
                         "definite_article", "possessive_suffix"))
        for c, v in ((15, 35), (38, 78)):
            surface = tokens(verses[c][v], mode="written")
            for word, stems in sorted(grouped[c, v].items()):
                for row in stems:
                    writer.writerow((f"{c}:{v}", word, surface[word - 1], row.lemma or "none", row.tag,
                                     numbers(sorted(row.features)), row.definite, row.possessive))


def main():
    audit = Audit(__file__)
    audit.measure("Distinct chapter pairs examined per source and comparison rule", len(tuple(combinations(SURAS, 2))), 6441)
    with (
        (FOLDER / "chapter-pair-scores.tsv").open("w", encoding="utf-8", newline="") as score_stream,
        (FOLDER / "winning-alignments.tsv").open("w", encoding="utf-8", newline="") as hit_stream,
    ):
        scores = csv.writer(score_stream, delimiter="\t", lineterminator="\n")
        scores.writerow(("source", "comparison", "first_chapter", "second_chapter", "matching_cells",
                         "forward_length", "forward_optimal_paths", "example_forward_native",
                         "reverse_length", "reverse_optimal_paths", "example_reverse_native",
                         "fixed_offset_maximum", "best_native_offsets", "fixed_reflection_maximum"))
        hits = csv.writer(hit_stream, delimiter="\t", lineterminator="\n")
        hits.writerow(("source", "comparison", "first_native", "second_native", "first_hafs",
                       "second_hafs", "native_offset", "first_written_verse", "second_written_verse"))
        for source, rows in reading_inputs():
            analyze(audit, scores, hits, source, "base letters", reading_keys(rows, "letters"), rows, False, 4)
            analyze(audit, scores, hits, source, "NFC written words", reading_keys(rows, "written"), rows, False, 4)

        grouped = grammar_inputs()
        hafs = [ReadingVerse(c, v, (v,), text) for c, verses in scripture("Uthmani").items() for v, text in verses.items()]
        policies = (
            ("written Buckwalter", lambda row: row.form, False, 4),
            ("stem lemma", lambda row: row.lemma or row.form, True, 5),
            ("stem lemma with tag", lambda row: (row.lemma or row.form, row.tag), True, 4),
            ("stem lemma with tag and features",
             lambda row: (row.lemma or row.form, row.tag, tuple(sorted(row.features))), False, 4),
        )
        for mode, signature, extra, runner_up in policies:
            analyze(audit, scores, hits, "Quranic Arabic Corpus v0.4", mode,
                    corpus_keys(grouped, signature), hafs, extra, runner_up)
        write_morphology(grouped)
    audit.save()


if __name__ == "__main__":
    main()
