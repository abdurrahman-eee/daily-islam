"""Check the additional numerical claims in the publisher's public website source."""

import csv
import sys
from itertools import product
from math import isqrt
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, abjad, find, letters, scripture, tokens, verse_body
from readings import tanzil_metadata

ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
SCRIPT_FORMS = str.maketrans("ىؤئة", "يويه")
PLANTS = (
    (4, "الزرع", 5, 11),
    (5, "الزيتون", 7, 9),
    (6, "النخل", 6, 10),
    (7, "الأعناب", 6, 10),
    (10, "الثمرت", 6, 10),
)
ABJAD_CARDS = {
    2: (18, 3344), 17: (7, 3280), 19: (6, 1632),
    22: (11, 3376), 61: (23, 7712), 116: (22, 9088),
}
ABJAD_VARIANTS = {
    "ى": ("ي", "ا", ""),
    "ة": ("ه", "ت", ""),
    "ؤ": ("و", "ا", ""),
    "ئ": ("ي", "ا", ""),
    "ء": ("ا", ""),
}


def listing(values):
    return ", ".join(map(str, values)) or "none"


def prime_rank(number):
    primes = [n for n in range(2, number + 1) if all(n % d for d in range(2, isqrt(n) + 1))]
    return len(primes) if primes and primes[-1] == number else "composite"


def digit_sum(number):
    return sum(map(int, str(number)))


def metadata_checks(audit):
    metadata = tanzil_metadata()
    titles = metadata.findall("suras/sura")
    title_hits = [int(row.attrib["index"]) for row in titles if "ط" in row.attrib["name"]]
    openings = sorted({row.chapter for row in find(tags=("INL",)) if row.verse == 1 and row.form.startswith("T")})
    audit.measure("Chapters whose Tanzil title contains ṭāʾ", listing(title_hits), "20, 35, 52, 65, 82, 83, 86")
    audit.measure("First chapter in both the title and tagged opening groups", min(set(title_hits) & set(openings)), 20)
    audit.measure("Number of ṭāʾ titles times number of ṭāʾ openings", len(title_hits) * len(openings), 28)
    audit.measure("Ṭāʾ position in the conventional Arabic alphabet", ALPHABET.index("ط") + 1, len(openings) ** 2)
    starts = [int(row.attrib["aya"]) for row in metadata.findall("rukus/ruku") if row.attrib["sura"] == "16"]
    audit.measure("An-Naḥl rukūʿ sections in Tanzil metadata", len(starts), 16)
    audit.measure("An-Naḥl rukūʿ starting verses", listing(starts))
    audit.measure("Prime ranks of 11 and 103", listing(map(prime_rank, (11, 103))), "5, 27")
    audit.measure("Sum of prime ranks of 11 and 103", prime_rank(11) + prime_rank(103), 32)
    audit.measure("11 plus 103 compared with the number of chapters", 11 + 103, len(titles))
    ranks = [ALPHABET.index(letter) + 1 for letter in "عسل"]
    audit.measure("Alphabetic positions in عسل", listing(ranks), "18, 12, 23")
    audit.measure("Sum of alphabetic positions in عسل", sum(ranks), 53)
    audit.measure("Prime rank of that sum", prime_rank(sum(ranks)), 16)


def check_edition(audit, edition):
    data = scripture(edition)
    chapter = {v: verse_body(edition, 16, v) for v in data[16]}
    words = {v: tokens(t) for v, t in chapter.items()}
    sizes = {v: len(letters(t)) for v, t in chapter.items()}
    scores = {v: abjad(t) for v, t in chapter.items()}
    counts = {v: len(w) for v, w in words.items()}

    def measure(rule, actual, expected=None):
        return audit.measure(f"{edition}: {rule}", actual, expected)

    max_ta = {(c, v): letters(verse_body(edition, c, v)).count("ط") for c, vs in data.items() for v in vs}
    maximum = max(max_ta.values())
    measure("Maximum written ṭāʾ letters in one verse", maximum, 4)
    measure("All verses with the maximum number of ṭāʾ letters",
            listing(f"{c}:{v}" for (c, v), amount in max_ta.items() if amount == maximum), "5:5, 5:6, 24:21, 24:26")

    for unit, values in (("words", counts), ("base letters", sizes)):
        smallest, largest = min(values.values()), max(values.values())
        measure(f"Shortest verse in chapter 16 by {unit}", listing(v for v, n in values.items() if n == smallest), "16")
        measure(f"Longest verse in chapter 16 by {unit}", listing(v for v, n in values.items() if n == largest), "92")
    measure("Base letters in 16:92", sizes[92], 128)
    measure("Written words in 16:92", counts[92], 32)
    seen = set(letters(chapter[16], unify_alif=True).translate(SCRIPT_FORMS))
    missing = [letter for letter in ALPHABET if letter not in seen]
    measure("Letters of the 28-letter alphabet absent from 16:16", len(missing), 16)
    measure("Absent letters in alphabet order", listing(missing))
    bee_words = counts[68] + counts[69]
    measure("Written words in 16:68–69", bee_words, 37)
    measure("Concatenate the word count of 16:68–69 and its final verse number", int(f"{bee_words}69"), 3769)

    for index, card_word, size, digit in PLANTS:
        actual_word = words[11][index - 1].removeprefix("و")
        for label, word in (("spelling printed on the card", card_word), ("written verse form", actual_word)):
            digit_total = digit_sum(abjad(word))
            measure(f"16:11 word {index}, {label} ({word}), letter count / digit sum / combined",
                    f"{len(word)} / {digit_total} / {len(word) + digit_total}", f"{size} / {digit} / 16")
    measure("Abjad value of الزرع", abjad(words[11][3]), 308)
    measure("Verses with exactly 16 written words", listing(v for v, n in counts.items() if n == 16), "11, 103")

    abjad_multiples = [v for v, score in scores.items() if score % 16 == 0]
    measure("Count of verses with Abjad divisible by 16", len(abjad_multiples), 6)
    measure("Verse numbers with Abjad divisible by 16", listing(abjad_multiples), listing(ABJAD_CARDS))
    for verse, (word_count, score) in ABJAD_CARDS.items():
        measure(f"16:{verse} card word count / Abjad value", f"{counts[verse]} / {scores[verse]}", f"{word_count} / {score}")
    abjad_words = sum(counts[v] for v in abjad_multiples)
    total_abjad = sum(scores[v] for v in abjad_multiples)
    measure("Words in verses with Abjad divisible by 16", abjad_words, 87)
    measure("Abjad sum over those verses", total_abjad, 28432)
    measure("Abjad sum over those verses divided by 16", total_abjad // 16, 1777)
    word_multiples = [v for v, n in counts.items() if n % 16 == 0]
    measure("Verse numbers with word counts divisible by 16", listing(word_multiples), "11, 35, 45, 65, 90, 92, 103")
    measure("Sum of those verse numbers", sum(word_multiples), 441)
    measure("Sum of verse numbers plus size of that selection", sum(word_multiples) + len(word_multiples), 448)
    measure("Sum of verse numbers plus words in the Abjad-divisible selection", sum(word_multiples) + abjad_words, 528)


def check_abjad_variants(audit, writer, edition):
    chapter = {verse: letters(verse_body(edition, 16, verse), unify_alif=True)
               for verse in scripture(edition)[16]}
    best = 0
    for variants in product(*ABJAD_VARIANTS.values()):
        substitutions = str.maketrans(dict(zip(ABJAD_VARIANTS, variants, strict=True)))
        scores = {verse: abjad(text.translate(substitutions)) for verse, text in chapter.items()}
        matched = [v for v, (_, target) in ABJAD_CARDS.items() if scores[v] == target]
        divisible = [v for v, total in scores.items() if total % 16 == 0]
        writer.writerow((edition, *(char or "omit" for char in variants), listing(matched), len(matched),
                         listing(divisible), sum(scores[v] for v in divisible)))
        best = max(best, len(matched))
    audit.measure(f"{edition}: most printed Abjad card values reproduced by one alternate rule", best, 6)


def main():
    audit = Audit(__file__)
    metadata_checks(audit)
    output = Path(__file__).with_name("abjad-sensitivity.tsv")
    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("edition", *ABJAD_VARIANTS, "published_verse_values_matched", "matched_count",
                         "verses_divisible_by_16", "abjad_sum_of_divisible_verses"))
        for edition in EDITIONS:
            check_edition(audit, edition)
            check_abjad_variants(audit, writer, edition)
    audit.save()


if __name__ == "__main__":
    main()
