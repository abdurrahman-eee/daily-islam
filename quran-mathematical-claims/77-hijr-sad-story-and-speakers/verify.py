"""Locate standalone qāla in the seven previously defined creation accounts."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, find, tokens
from readings import reading_inputs
from verse_pairs import CREATION_ACCOUNTS

FOLDER = Path(__file__).resolve().parent
MAIN_REFS = {
    15: (28, 32, 33, 34, 36, 37, 39, 41),
    38: (71, 75, 76, 77, 79, 80, 82, 84),
}
ACCOUNT_COUNTS = {2: 4, 7: 9, 15: 8, 17: 3, 18: 0, 20: 2, 38: 8}


def in_account(chapter, verses):
    if chapter not in CREATION_ACCOUNTS:
        return False
    start, end = CREATION_ACCOUNTS[chapter]
    return any(start <= verse <= end for verse in verses)


def sequence(verses):
    return ", ".join(map(str, verses))


def counts_summary(counts):
    return "; ".join(f"{chapter}: {counts[chapter]}" for chapter in CREATION_ACCOUNTS)


def report(audit, source, hits):
    for chapter, expected in MAIN_REFS.items():
        # A merged native verse may contain canonical 38:84 and 38:85.
        # The Arabic snapshot then establishes the mapped group containing qāla.
        observed = sequence("/".join(map(str, group)) for group in hits[chapter])
        label = f"{source}: mapped verse groups with standalone qāla in chapter {chapter}"
        expected_groups = [str(verse) for verse in expected]
        if chapter == 38 and source in {"Warsh", "Qālūn", "Al-Dūrī from Abū ʿAmr", "Al-Sūsī"}:
            expected_groups[-1] = "84/85"
        audit.measure(label, observed, sequence(expected_groups))
    actual = {chapter: len(hits[chapter]) for chapter in CREATION_ACCOUNTS}
    audit.measure(f"{source}: standalone qāla token counts by chapter in the selected accounts",
                  counts_summary(actual), counts_summary(ACCOUNT_COUNTS))


def main():
    audit = Audit(__file__)
    corpus_hits = defaultdict(list)
    for entry in find("qaAla", tags=("V",), features=("PERF",)):
        # Exact Buckwalter word form excludes prefixed, dual and plural forms.
        if entry.form == "qaAla" and in_account(entry.chapter, (entry.verse,)):
            corpus_hits[entry.chapter].append((entry.verse,))
    report(audit, "Corpus v0.4", corpus_hits)

    with (FOLDER / "speech-markers.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("source", "chapter", "native_verse", "mapped_hafs_verses", "token", "form"))
        for source, rows in reading_inputs():
            hits = defaultdict(list)
            for row in rows:
                if not in_account(row.chapter, row.hafs_verses):
                    continue
                for position, word in enumerate(tokens(row.text), 1):
                    if word == "قال":
                        hits[row.chapter].append(row.hafs_verses)
                        writer.writerow((source, row.chapter, row.native_verse,
                                         sequence(row.hafs_verses), position, word))
            report(audit, source, hits)
    audit.save()


if __name__ == "__main__":
    main()
