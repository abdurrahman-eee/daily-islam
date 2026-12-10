"""Recompute written-letter numerology under documented Arabic counting rules."""

import csv
import hashlib
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS as BUNDLED_EDITIONS, find, letters, require, scripture

FOLDER = Path(__file__).resolve().parent
MINIMAL = "Uthmani Minimal"
MINIMAL_NAME = "quran-uthmani-minimal-1.1.txt"
MINIMAL_HASH = "b58872d2c299d718b49098605749f79d3463bfa8989e8045fb15aff5fd3a645c"
EDITIONS = (*BUNDLED_EDITIONS, MINIMAL)
ALIF_SHAPES = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
OTHER_CARRIERS = str.maketrans({"ؤ": "و", "ئ": "ي"})
SMALL_LETTERS = {"ۥ": "و", "ۦ": "ي"}
INITIAL_SYMBOLS = dict(zip("AlmSrkhyETsHqn", "المصركهيعطسحقن"))
INITIAL_NAMES = dict(zip(
    "المصركهيعطسحقن",
    ("ألف", "لام", "ميم", "صاد", "راء", "كاف", "هاء", "ياء", "عين", "طاء", "سين", "حاء", "قاف", "نون"),
))
CHAPTERS = (1, 7, 19, 36, 38, 40, 41, 42, 43, 44, 45, 46, 50, 68, 108)


@dataclass(frozen=True)
class Policy:
    carriers: str = "preserve"
    fold_maqsura: bool = False
    expand_shadda: bool = False
    expand_dagger: bool = False
    expand_small: bool = False
    printed_hamza: bool = False
    marked_sin: bool = False
    keep_heading: bool = False
    expand_initials: bool = False


@cache
def edition_text(edition):
    if edition != MINIMAL:
        return scripture(edition)
    raw = (FOLDER / "sources" / MINIMAL_NAME).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == MINIMAL_HASH, "Uthmani Minimal source checksum mismatch")
    verses = defaultdict(dict)
    for line in raw.decode("utf-8-sig").splitlines():
        if not line[:1].isdigit():
            continue
        c, v, arabic = line.split("|", 2)
        c, v = int(c), int(v)
        require(v == len(verses[c]) + 1, f"Unexpected verse sequence at {c}:{v}")
        verses[c][v] = arabic
    expected = scripture("Uthmani")
    require(list(verses) == list(expected) and all(list(v) == list(expected[c]) for c, v in verses.items()),
            "Uthmani Minimal verse IDs do not match the bundled Uthmani text")
    return verses


@cache
def clusters(text):
    """Group canonically decomposed base characters with following marks."""
    parts = []
    for char in unicodedata.normalize("NFD", text):
        if unicodedata.category(char).startswith("M") and parts:
            parts[-1] += char
        else:
            parts.append(char)
    return tuple(parts)


@cache
def base_letters(text, policy):
    output = []
    for cluster in clusters(text):
        base = cluster[0]
        marks = cluster[1:]
        if base == "ـ":
            if policy.printed_hamza and "ٔ" in marks:
                output.append("ء")
            if policy.expand_dagger and "ٰ" in marks:
                output.append("ا")
            continue
        if base in SMALL_LETTERS:
            if policy.expand_small:
                output.append(SMALL_LETTERS[base])
            continue
        if not base.isalpha():
            continue

        composed = unicodedata.normalize("NFC", cluster)
        form = composed[0].replace("ٱ", "ا")
        if policy.carriers in ("fold alifs", "fold all carriers"):
            form = form.translate(ALIF_SHAPES)
        if policy.carriers == "fold all carriers":
            form = form.translate(OTHER_CARRIERS)
        if policy.fold_maqsura and form == "ى":
            form = "ي"
        if policy.marked_sin and form == "ص" and "ۜ" in marks:
            form = "س"

        output.append(form)
        if policy.expand_shadda and "ّ" in marks:
            output.append(form)
        if policy.expand_dagger and "ٰ" in marks:
            output.append("ا")
    return "".join(output)


@cache
def verse_tokens(edition, chapter, verse):
    text = edition_text(edition)[chapter][verse]
    return tuple(word for word in text.split() if base_letters(word, Policy()))


@cache
def heading_length(edition, chapter, verse):
    if chapter == 1 or verse != 1:
        return 0
    heading = tuple(letters(t) for t in verse_tokens(edition, 1, 1))
    require(len(heading) == 4, "Unexpected basmala token count")
    starts = tuple(letters(t) for t in verse_tokens(edition, chapter, verse)[:4])
    return len(heading) if starts == heading else 0


@cache
def tagged_initials():
    return {row.ref: "".join(INITIAL_SYMBOLS[c] for c in row.form if c.isalpha())
            for row in find(tags=("INL",))}


def verse_words(edition, chapter, verse, policy):
    words = verse_tokens(edition, chapter, verse)
    offset = heading_length(edition, chapter, verse)
    initial_words = tagged_initials() if policy.expand_initials else {}
    for display_index, word in enumerate(words, 1):
        if not policy.keep_heading and display_index <= offset:
            continue
        symbol = initial_words.get((chapter, verse, display_index - offset))
        if symbol:
            observed = base_letters(word, Policy())
            require(observed == symbol, f"Initials diverge at {edition} {chapter}:{verse}: {observed} vs {symbol}")
            word = " ".join(INITIAL_NAMES[c] for c in symbol)
        yield base_letters(word, policy)


def chapter_letters(edition, chapter, policy):
    return "".join(word for verse in edition_text(edition)[chapter]
                   for word in verse_words(edition, chapter, verse, policy))


def letter_totals(edition, policy):
    """Return the named targets under exactly one edition and one counting policy."""
    opening = tuple(sum(map(len, verse_words(edition, 1, v, policy))) for v in range(1, 8))
    kawthar = tuple("".join(verse_words(edition, 108, v, policy)) for v in range(1, 4))
    counts = {c: Counter(chapter_letters(edition, c, policy)) for c in CHAPTERS if c not in (1, 108)}
    return {
        "Basmala letters at 1:1": (opening[0], 19),
        "Fatiha verse lengths": (", ".join(map(str, opening)), "19, 17, 12, 11, 19, 18, 43"),
        "Fatiha concatenated lengths mod 19": (int("1" + "".join(map(str, opening))) % 19, 0),
        "Kawthar distinct letters in 108:1": (len(set(kawthar[0])), 10),
        "Kawthar distinct letters in 108:2": (len(set(kawthar[1])), 10),
        "Kawthar distinct letters in 108:3": (len(set(kawthar[2])), 10),
        "Kawthar letters occurring once in chapter 108": (sum(n == 1 for n in Counter("".join(kawthar)).values()), 10),
        "Kawthar nḥr start position in 108:2": (kawthar[1].find("نحر") + 1, 10),
        "Qāf in chapter 42": (counts[42]["ق"], 57),
        "Qāf in chapter 50": (counts[50]["ق"], 57),
        "Yāʾ plus sīn in chapter 36": (counts[36]["ي"] + counts[36]["س"], 285),
        "Nūn in chapter 68": (counts[68]["ن"], 133),
        "Ṣād across chapters 7, 19, and 38": (sum(counts[c]["ص"] for c in (7, 19, 38)), 152),
        "Ḥāʾ plus mīm across chapters 40–46":
            (sum(counts[c]["ح"] + counts[c]["م"] for c in range(40, 47)), 2147),
        "Kāf, hāʾ, yāʾ, ʿayn and ṣād in chapter 19": (sum(counts[19][c] for c in "كهيعص"), 798),
    }


def check_invariants(edition):
    all_chapters = edition_text(edition)
    basmala_headings = {c for c in all_chapters if heading_length(edition, c, 1)}
    require(basmala_headings == set(range(2, 115)) - {9}, f"Unexpected heading placement for {edition}")
    baseline = Policy()
    for verses in all_chapters.values():
        for text in verses.values():
            require(base_letters(text, baseline) == letters(text), f"Baseline mismatch in {edition}")
    for (chapter, verse, index), expected in tagged_initials().items():
        tokens = verse_tokens(edition, chapter, verse)
        observed = base_letters(tokens[heading_length(edition, chapter, verse) + index - 1], baseline)
        require(observed == expected, f"Initial alignment mismatch in {edition} at {chapter}:{verse}")
    examples = (
        ("أ", baseline, "أ"),
        ("أ", Policy(carriers="fold alifs"), "ا"),
        ("ـٔ", Policy(printed_hamza=True), "ء"),
        ("بَّ", Policy(expand_shadda=True), "بب"),
        ("مَٰ", Policy(expand_dagger=True), "ما"),
        ("مـٰ", Policy(expand_dagger=True), "ما"),
        ("هُۥٓ", Policy(expand_small=True), "هو"),
        ("صْۜ", Policy(marked_sin=True), "س"),
        ("إِنَّآ", Policy(carriers="fold alifs", expand_shadda=True), "اننا"),
    )
    for text, policy, expected in examples:
        require(base_letters(text, policy) == expected, f"Unicode rule failed for {text!r}")


def matrix_rows():
    # Cross the normalizer options independently. Initial spelling and heading
    # conventions get their own comparisons so letter names are never inferred
    # from an accidental text match.
    for options in product(("preserve", "fold alifs", "fold all carriers"), (False, True), (False, True),
                           (False, True), (False, True)):
        yield Policy(*options)
    yield Policy(printed_hamza=True)
    yield Policy(marked_sin=True)
    yield Policy(keep_heading=True)
    yield Policy(expand_initials=True)
    yield Policy(keep_heading=True, expand_initials=True)


def write_matrix():
    with (FOLDER / "sensitivity.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("edition", "carrier_policy", "fold_maqsurah", "double_shadda", "count_dagger_alif",
                         "count_small_waw_ya", "count_tatweel_hamza", "substitute_small_sin",
                         "include_heading", "spell_initials", "target", "expected", "observed", "matches"))
        total = 0
        for edition in EDITIONS:
            for policy in matrix_rows():
                decisions = (policy.carriers, policy.fold_maqsura, policy.expand_shadda, policy.expand_dagger,
                             policy.expand_small, policy.printed_hamza, policy.marked_sin, policy.keep_heading,
                             policy.expand_initials)
                for target, (observed, expected) in letter_totals(edition, policy).items():
                    writer.writerow((edition, *decisions, target, expected, observed, expected == observed))
                    total += 1
        return total


def write_evidence():
    examples = ((1, 1), (1, 2), (1, 4), (1, 7), (2, 245), (7, 69), (36, 1),
                (42, 1), (42, 2), (50, 1), (68, 1), (91, 11), (108, 1), (108, 2), (108, 3))
    columns = (
        Policy(),
        Policy(carriers="fold all carriers", fold_maqsura=True),
        Policy(expand_shadda=True),
        Policy(expand_dagger=True),
        Policy(expand_small=True),
        Policy(printed_hamza=True),
        Policy(marked_sin=True),
    )
    with (FOLDER / "orthography-evidence.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("edition", "chapter", "verse", "numbered_body_token", "source_token", "NFC_form",
                         "NFD_codepoints", "written_base", "fold_carriers_and_maqsurah", "double_shadda",
                         "expand_dagger_alif", "expand_small_waw_ya", "retain_carrierless_hamza", "substitute_small_sin"))
        for edition in EDITIONS:
            for chapter, verse in examples:
                words = verse_tokens(edition, chapter, verse)[heading_length(edition, chapter, verse):]
                for index, token in enumerate(words, 1):
                    codepoints = " ".join(f"U+{ord(c):04X}" for c in unicodedata.normalize("NFD", token))
                    writer.writerow((edition, chapter, verse, index, token,
                                     unicodedata.normalize("NFC", token), codepoints,
                                     *(base_letters(token, policy) for policy in columns)))


def main():
    audit = Audit(__file__)
    for edition in EDITIONS:
        check_invariants(edition)
        baseline = Policy()
        for target, (observed, expected) in letter_totals(edition, baseline).items():
            audit.measure(f"{edition}, written base: {target}", observed, expected)

        comparisons = (
            ("count shadda twice", Policy(expand_shadda=True),
             ("Basmala letters at 1:1", "Nūn in chapter 68", "Ḥāʾ plus mīm across chapters 40–46")),
            ("count dagger alif and double shadda", Policy(expand_shadda=True, expand_dagger=True),
             ("Basmala letters at 1:1", "Fatiha verse lengths", "Fatiha concatenated lengths mod 19")),
            ("fold only alif variants", Policy(carriers="fold alifs"),
             ("Kawthar distinct letters in 108:1", "Kawthar distinct letters in 108:2",
              "Kawthar distinct letters in 108:3", "Kawthar letters occurring once in chapter 108")),
            ("fold all hamza carriers and maqsurah", Policy(carriers="fold all carriers", fold_maqsura=True),
             ("Yāʾ plus sīn in chapter 36", "Kāf, hāʾ, yāʾ, ʿayn and ṣād in chapter 19")),
            ("substitute marked small sīn", Policy(marked_sin=True),
             ("Ṣād across chapters 7, 19, and 38",)),
            ("count headings", Policy(keep_heading=True),
             ("Nūn in chapter 68", "Ḥāʾ plus mīm across chapters 40–46")),
            ("spell disjoint initials", Policy(expand_initials=True),
             ("Nūn in chapter 68", "Qāf in chapter 42", "Qāf in chapter 50")),
            ("spell disjoint initials and count headings", Policy(keep_heading=True, expand_initials=True),
             ("Nūn in chapter 68", "Qāf in chapter 42", "Qāf in chapter 50")),
        )
        for label, policy, targets in comparisons:
            measured = letter_totals(edition, policy)
            for target in targets:
                observed, expected = measured[target]
                audit.measure(f"{edition}, {label}: {target}", observed, expected)

        # A one-off madda composition example explains a prior exact-suffix audit.
        verse = verse_tokens(edition, 91, 11)[-1]
        audit.measure(f"{edition}, written suffix of 91:11", base_letters(verse, baseline)[-2:])
        audit.measure(f"{edition}, fold alifs: 91:11 ends with ها",
                      base_letters(verse, Policy(carriers="fold alifs")).endswith("ها"), True)

    write_evidence()
    total = write_matrix()
    audit.save()
    print(f"Checked {len(EDITIONS)} editions, 30 initial positions per edition, and {total} sensitivity rows.")


if __name__ == "__main__":
    main()
