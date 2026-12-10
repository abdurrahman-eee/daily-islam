"""Audit phrase candidates against a pinned Quranic Arabic Corpus treebank projection."""

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find, require, scripture

FOLDER = Path(__file__).resolve().parent
TREEBANK_HASH = "9a9037b23c2d8309838171af1b1d4d99528a4f07f8298e97a9d7fa04ce952491"
WORD = re.compile(r"(?P<nodes>n\d+(?:, n\d+)*) = word\((\d+):(\d+):(\d+)\)")
EDGE = re.compile(r"(?P<relation>[A-Za-z-]+)\((?P<left>n\d+) - (?P<right>n\d+)\)")
COVERAGE_HEADER = ("chapter", "verse", "word_positions_in_treebank")
EDGE_HEADER = ("group", "chapter", "verse", "first_word", "second_word", "coverage", "direct_relations")


def pairs():
    candidates = {}
    people = find(">aSoHa`b")
    for meaning, lemma in (("garden", "jan~ap"), ("fire", "naAr"), ("blaze", "jaHiym")):
        target = {row.ref for row in find(lemma, definite=True)}
        candidates["people of " + meaning] = {
            (r.chapter, r.verse, r.word, r.word + 1) for r in people
            if (r.chapter, r.verse, r.word + 1) in target
        }
    heavens = {r.ref for r in find("samaA^'", features=("FP",))}
    candidates["seven heavens"] = {
        (r.chapter, r.verse, min(r.word, neighbour), max(r.word, neighbour))
        for r in find("saboE")
        for neighbour in (r.word - 1, r.word + 1)
        if (r.chapter, r.verse, neighbour) in heavens
    }
    sea = {r.ref for r in find("baHor", features=("M",), definite=True)}
    candidates["land and sea"] = {
        (r.chapter, r.verse, r.word, r.word + 1)
        for r in find("bar~", features=("M", "GEN"), definite=True)
        if (r.chapter, r.verse, r.word + 1) in sea
    }
    return candidates


def project(path, candidates):
    contents = path.read_bytes()
    require(hashlib.sha256(contents).hexdigest() == TREEBANK_HASH, "Unexpected treebank source SHA-256")
    coverage = defaultdict(set)
    jointly_present = set()
    direct = defaultdict(set)
    target_refs = set().union(*candidates.values())
    for graph in contents.decode("utf-8").split("\ngo\n"):
        nodes = {}
        for line in graph.splitlines():
            if match := WORD.fullmatch(line):
                c, v, w = map(int, match.groups()[1:])
                coverage[c, v].add(w)
                for node in match["nodes"].split(", "):
                    nodes[node] = (c, v, w)
        refs = set(nodes.values())
        for c, v, first, second in target_refs:
            if {(c, v, first), (c, v, second)} <= refs:
                jointly_present.add((c, v, first, second))
        for line in graph.splitlines():
            match = EDGE.fullmatch(line)
            if not match or match["left"] not in nodes or match["right"] not in nodes:
                continue
            a, b = sorted((nodes[match["left"]], nodes[match["right"]]))
            if a[:2] == b[:2]:
                ref = (*a, b[2])
                if ref in target_refs:
                    direct[ref].add(match["relation"])
    verse_ids = {(c, v) for c, verses in scripture("Uthmani").items() for v in verses}
    require(coverage.keys() <= verse_ids, "Treebank verse outside Tanzil numbering")
    write_tsv("verse-coverage.tsv", COVERAGE_HEADER,
              ((c, v, len(coverage[c, v])) for c, v in sorted(verse_ids)))
    rows = []
    for group, refs in candidates.items():
        for c, v, first, second in sorted(refs):
            ref = (c, v, first, second)
            if ref in jointly_present:
                state = "same graph"
            elif first in coverage[c, v] and second in coverage[c, v]:
                state = "separate graphs"
            elif coverage[c, v]:
                state = "words missing in annotated verse"
            else:
                state = "verse not annotated"
            rows.append((group, *ref, state, ", ".join(sorted(direct[ref]))))
    write_tsv("phrase-evidence.tsv", EDGE_HEADER, rows)


def write_tsv(filename, header, rows):
    with (FOLDER / filename).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_tsv(filename, expected_header):
    with (FOLDER / filename).open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, delimiter="\t")
        require(tuple(next(reader)) == expected_header, f"Unexpected schema in {filename}")
        return list(reader)


def summarize(candidates):
    coverage_entries = read_tsv("verse-coverage.tsv", COVERAGE_HEADER)
    coverage = {(int(c), int(v)): int(words) for c, v, words in coverage_entries}
    texts = {(c, v) for c, verses in scripture("Uthmani").items() for v in verses}
    require(coverage.keys() == texts and len(coverage_entries) == len(coverage), "Coverage IDs differ")
    audit = Audit(__file__)
    audit.measure("Verses with at least one explicit word in the pinned syntax data",
                  sum(bool(words) for words in coverage.values()))
    audit.measure("Verses with zero explicit words in the pinned syntax data",
                  sum(words == 0 for words in coverage.values()))
    pairs_by_group = defaultdict(set)
    counts = defaultdict(Counter)
    entries = read_tsv("phrase-evidence.tsv", EDGE_HEADER)
    for group, chapter, verse, first, second, state, labels in entries:
        c, v, w1, w2 = map(int, (chapter, verse, first, second))
        require((c, v, w1, w2) not in pairs_by_group[group], "Duplicate phrase row")
        pairs_by_group[group].add((c, v, w1, w2))
        require((state == "verse not annotated") == (coverage[c, v] == 0), "Conflicting coverage")
        if state == "same graph":
            counts[group]["pairs together"] += 1
            for label in filter(None, labels.split(", ")):
                counts[group][label] += 1
            if not labels:
                counts[group]["no direct edge"] += 1
        else:
            require(not labels, "Direct edge on pair without joint coverage")
            counts[group][state] += 1
    require(dict(pairs_by_group) == candidates, "Morphology candidates and treebank index disagree")
    claimed_lexical_counts = {"people of garden": 13, "people of fire": 20, "people of blaze": 6,
                              "seven heavens": 7, "land and sea": 7}
    for group in candidates:
        report = counts[group]
        audit.measure(f"{group}: adjacent morphology candidates", len(candidates[group]),
                      claimed_lexical_counts[group])
        audit.measure(f"{group}: two explicit words in the same graph", report.pop("pairs together", 0))
        for label, count in sorted(report.items()):
            audit.measure(f"{group}: {label}", count)
    audit.save()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, help="rebuild the TSV projections from the pinned raw treebank file")
    args = cli.parse_args()
    candidates = pairs()
    if args.source:
        project(args.source, candidates)
    summarize(candidates)


if __name__ == "__main__":
    main()
