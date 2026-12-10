"""Recompute the structural claims from the bundled Arabic text."""

import csv
import sys
from collections import Counter
from itertools import accumulate, chain
from math import prod
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import ALIF_UNIFIED, Audit, EDITIONS, abjad, letters, scripture
from readings import reading_inputs

PUBLISHED_NUMBERS = {
    5: "176756460623081710545966",
    6: "11978617581126181124119836181072436009",
    7: "60094310721883619241116181258117786191",
    8: "11978636136748198559222678306296413413910143",
    9: "111978621758131261841124151983661810727436009",
    10: (
        "171192604013030513020084050130200810402171308404303052002130703040105031213020084050130200810404114"
        "030201064013041050519110120507024611012050604007010506181545011309020091304060400100104074390200913"
        "0700105015070404007030105401000102001304010008006270301054063011308001301050"
    ),
    11: "12222225",
}
ARTICLE_ALIFS = str.maketrans("أإ", "اا")


def encode(prefix, fields):
    return str(prefix) + "".join(map(str, fields))


def allah_letter_counts(text, substitutions):
    counts = Counter(text.translate(substitutions))
    return [counts[letter] for letter in "الله"]


def article_numbers(verses):
    lengths = list(map(len, verses))
    sums = list(map(abjad, verses))
    pairs = tuple(chain.from_iterable(zip(lengths, sums, strict=True)))
    interleaved = zip(range(1, len(verses) + 1), lengths, sums, strict=True)
    letter_fields = [
        encode(number, (len(verse), *map(abjad, verse)))
        for number, verse in enumerate(verses, 1)
    ]
    return {
        5: encode(1, (abs(length - value) for length, value in zip(lengths, sums, strict=True))),
        6: encode(1, pairs),
        7: "".join(map(str, (*reversed(pairs), 1))),
        8: encode(1, chain.from_iterable(zip(accumulate(lengths), accumulate(sums), strict=True))),
        9: encode(1, chain.from_iterable(interleaved)),
        10: encode(17, letter_fields),
        11: encode(1, allah_letter_counts("".join(verses), ARTICLE_ALIFS)),
    }


def audit_article(audit):
    output = Path(__file__).with_name("article-comparisons.tsv")
    with output.open("w", encoding="utf-8", newline="") as stream:
        rows = csv.writer(stream, delimiter="\t", lineterminator="\n")
        rows.writerow(("source", "point", "rule", "encoded_integer", "published_integer", "digits",
                       "remainder_mod_19"))
        for label, reading in reading_inputs():
            verses = [letters(row.text) for row in reading if row.chapter == 1]
            generated = article_numbers(verses)
            exact = []
            remainders = []
            for point, value in generated.items():
                expected = PUBLISHED_NUMBERS[point]
                remainder = int(value) % 19
                if value == expected:
                    exact.append(str(point))
                remainders.append(str(remainder))
                rows.writerow((label, point, "article code", value, expected, len(value), remainder))

            chapter_only_number = "1" + generated[10][2:]
            folded_count = encode(1, allah_letter_counts("".join(verses), ALIF_UNIFIED))
            for point, name, value in ((10, "prefix 1", chapter_only_number),
                                       (11, "fold alif with maddah as well", folded_count)):
                rows.writerow((label, point, name, value, PUBLISHED_NUMBERS[point], len(value), int(value) % 19))
            audit.measure(f"{label}: points 5–11 reproducing the printed integer",
                          ", ".join(exact) or "none", "5, 6, 7, 8, 9, 10, 11")
            audit.measure(f"{label}: remainders mod 19 for points 5–11 in article order",
                          ", ".join(remainders), "0, 0, 0, 0, 0, 0, 0")
            if label == "Tanzil Uthmani Minimal 1.1":
                audit.measure("Uthmani Minimal: point 10 with prefix 1, remainder mod 19",
                              int(chapter_only_number) % 19)
            if label == "Tanzil Uthmani 1.0.2":
                audit.measure("Uthmani: point 11 after folding alif with maddah", int(folded_count), 12222225)


audit = Audit(__file__)
for edition in EDITIONS:
    verses = scripture(edition)[1]
    lengths = [len(letters(verse)) for verse in verses.values()]
    concatenated = int("1" + "".join(map(str, verses)))
    encoded_lengths = int("1" + "".join(map(str, lengths)))
    audit.measure(f"{edition}: numbered verses", len(verses), 7)
    audit.measure(f"{edition}: base letters of 1:1", lengths[0], 19)
    audit.measure(f"{edition}: verse letter counts", ", ".join(map(str, lengths)), "19, 17, 12, 11, 19, 18, 43")
    audit.measure(f"{edition}: chapter plus verse number concatenation", concatenated, 11234567)
    audit.measure(f"{edition}: chapter plus verse numbers, remainder mod 19", concatenated % 19, 0)
    audit.measure(f"{edition}: verse length product", prod(lengths), 627005016)
    audit.measure(f"{edition}: verse length product, remainder mod 19", prod(lengths) % 19, 0)
    audit.measure(f"{edition}: chapter plus verse lengths, remainder mod 19", encoded_lengths % 19, 0)
audit_article(audit)
audit.save()
