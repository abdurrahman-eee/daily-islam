"""Recompute the publisher's claims and retain the inputs to each calculation."""

import csv
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, groupby
from math import isqrt, prod
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import ROOT, Audit, abjad, annotations, find, letters, require, tokens
from readings import reading_inputs, tanzil_metadata

FOLDER = Path(__file__).resolve().parent
BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
HAMZA_CARRIERS = str.maketrans("ؤئ", "اا")
ALPHABET_FOLD = str.maketrans("ىےیؤئءة", "يييوياه")
CENTER_FOLD = str.maketrans("ىےیؤئ", "يييوي")
PUBLISHED_ABJAD = {2: 3344, 17: 3280, 19: 1632, 22: 3376, 61: 7712, 116: 9088}
ABJAD_CARD_WORDS = dict(zip(PUBLISHED_ABJAD, (18, 7, 6, 11, 23, 22), strict=True))
WORD_MULTIPLES = (11, 35, 45, 65, 90, 92, 103)
BASE_EDITIONS = ("Tanzil Uthmani 1.0.2", "Tanzil Simple Plain 1.1")


def series(values):
    return ", ".join(map(str, values)) or "none"


def restore_hamza(text):
    """Keep hamza carried on tatweel even if another mark comes before it."""
    output = []
    base = None
    for char in unicodedata.normalize("NFD", text):
        if not unicodedata.category(char).startswith("M"):
            base = len(output)
        if char == "ٔ" and base is not None and output[base] == "ـ":
            output[base] = "ء"
        else:
            output.append(char)
    return unicodedata.normalize("NFC", "".join(output))


def alphabet_letters(text):
    return letters(restore_hamza(text), unify_alif=True).translate(ALPHABET_FOLD)


def body(row):
    if row.chapter != 1 and row.native_verse == 1 and tuple(tokens(row.text)[:4]) == BASMALA:
        return " ".join(tokens(row.text, mode="written")[4:])
    return row.text


def table(name, headings, rows):
    with (FOLDER / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(headings)
        writer.writerows(rows)


class Trace(Audit):
    def __init__(self):
        super().__init__(__file__)
        self.details = []

    def check(self, document, point, source, expected, observed, stage, inputs):
        self.measure(f"{document} {point} · {source}", observed, expected)
        self.details.append((document, point, source, stage, expected, observed,
                             "Comparison" if expected is None else "Matches" if expected == observed else "Differs",
                             inputs))

    def save(self):
        table("claim-trace.tsv", ("document", "claim", "input_snapshot", "stage", "expected",
                               "observed", "outcome", "intermediate_inputs"), self.details)
        return super().save()


def baqarah(audit, source, chapters, evidence):
    chapter = chapters[2]
    raw = [row.text for row in chapter]
    normalized = [tokens(text) for text in raw]
    numbered = [tokens(body(row)) for row in chapter]
    audit.check("Baq", "verse total", source, 286, len(chapter), "verse numbering", "native chapter 2")
    max_size = max(map(len, chapters.values()))
    audit.check("Baq", "chapter with the most verses", source, "2",
                series(c for c, verses in chapters.items() if len(verses) == max_size),
                "chapter ranking", f"largest native chapter has {max_size} verses")
    middle = len(chapter) // 2
    center = (middle, middle + 1) if len(chapter) % 2 == 0 else (middle + 1,)
    audit.check("Baq", "middle verse coordinates", source, "143", series(center),
                "verse position", f"{len(chapter)} numbered verses")
    audit.check("Baq", "equal halves after leaving out 143", source, "142, 142",
                series((len(raw[:142]), len(raw[143:]))), "interval endpoints", "1–142 and 144 through native end")
    aligned = [row for row in chapter if 143 in row.hafs_verses]
    wording = " ".join(alphabet_letters(word) for row in aligned for word in tokens(body(row)))
    audit.check("Baq", "phrase aligned to Ḥafṣ 2:143", source, True,
                "امه وسطا" in wording, "spelling and numbering alignment",
                f"native verse {series(row.native_verse for row in aligned)} · {wording}")

    def compare(words):
        left = Counter(word for verse in words[:142] for word in verse)
        right = Counter(word for verse in words[143:] for word in verse)
        return left, right, {word for word, count in left.items() if right[word] == count}

    for name, words in (("raw whitespace", [text.split() for text in raw]),
                        ("base letters with file heading", normalized),
                        ("base letters with heading removed", numbered)):
        left, right, matches = compare(words)
        audit.check("Baq", f"equal-frequency types, {name}", source, 143, len(matches), "tokenization and heading",
                    f"left tokens {left.total()}, right tokens {right.total()}, matching types {len(matches)}")
    raw_left, right, raw_matched = compare(normalized)
    body_left, _, body_matched = compare(numbered)
    for word in sorted(set(BASMALA) | raw_matched | body_matched):
        if word in BASMALA or source in BASE_EDITIONS:
            evidence.append((source, word, raw_left[word], body_left[word], right[word],
                             word in raw_matched, word in body_matched))


def fatiha_expected():
    path = ROOT / "18-al-fatiha-and-nineteen" / "article-comparisons.tsv"
    expected = {1: "19", 2: "11234567", 3: "627005016", 4: "119171211191843"}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["source"] == "Tanzil Uthmani Minimal 1.1" and row["rule"] == "article code":
                expected[int(row["point"])] = row["published_integer"]
    require(set(expected) == set(range(1, 12)), "Published Al-Fātiḥah values are incomplete")
    return expected


def fatiha(audit, source, chapter, expected, evidence):
    text = [letters(row.text) for row in chapter]
    counts = list(map(len, text))
    sums = list(map(abjad, text))
    verses = list(zip(counts, sums, strict=True))
    for row, normalized, length, value in zip(chapter, text, counts, sums, strict=True):
        evidence.append((source, row.native_verse, series(row.hafs_verses), row.text, normalized, length, value))

    def join(fields):
        return "".join(map(str, fields))

    values = {
        1: str(counts[0]),
        2: "1" + join(range(1, len(text) + 1)),
        3: str(prod(counts)),
        4: "1" + join(counts),
        5: "1" + join(abs(length - value) for length, value in verses),
        6: "1" + "".join(join(pair) for pair in verses),
        7: "".join(f"{value}{length}" for length, value in reversed(verses)) + "1",
        8: "1" + "".join(join(pair) for pair in zip(accumulate(counts), accumulate(sums), strict=True)),
        9: "1" + "".join(f"{n}{length}{value}" for n, (length, value) in enumerate(verses, 1)),
        10: "17" + "".join(f"{n}{len(line)}" + join(abjad(letter) for letter in line)
                           for n, line in enumerate(text, 1)),
    }
    whole = "".join(text).replace("أ", "ا").replace("إ", "ا")
    values[11] = "1" + join(whole.count(char) for char in "الله")
    for n, value in values.items():
        residue = 0
        for digit in value:
            residue = (10 * residue + int(digit)) % 19
        stage = "encoded input fields" if n != 11 else "alif normalization in the Allah letter census"
        audit.check("Fatiha", f"point {n}, exact printed value", source, expected[n], value, stage,
                    f"lengths {series(counts)} · Abjad {series(sums)} · {len(value)} digits · remainder {residue}")
    audit.check("Fatiha", "point 10, using the chapter number alone as prefix", source, None,
                int("1" + values[10][2:]) % 19, "encoded prefix", "1 replaces the code's 17")
    final_segment = str(len(text)) + str(counts[-1]) + join(map(abjad, text[-1]))
    displayed = "1" + values[10][2:-len(final_segment)] + str(len(text)) + join(map(abjad, text[-1]))
    audit.check("Fatiha", "point 10, displayed equation with final length field omitted", source, None,
                int(displayed) % 19, "encoded fields", f"chapter prefix 1 · {len(displayed)} digits")
    folded = whole.replace("آ", "ا")
    audit.check("Fatiha", "point 11, including alif with maddah", source, expected[11],
                "1" + join(folded.count(char) for char in "الله"), "alif normalization",
                f"أ, إ and آ folded · {whole.count('آ')} alif-with-maddah forms added")


def nahl(audit, source, chapters, evidence):
    chapter = {r.native_verse: body(r) for r in chapters[16]}
    sixteenths = {(c, 16): body(rows[15]) for c, rows in chapters.items() if len(rows) >= 16}
    prefix = {(16, v): line for v, line in chapter.items() if v <= 68}
    words = {v: tokens(line) for v, line in chapter.items()}
    size = {v: len(w) for v, w in words.items()}
    base_lengths = {v: len(letters(line)) for v, line in chapter.items()}
    bee = words[68].index("النحل")

    def check(point, expected, observed, stage, inputs, document="Nahl"):
        return audit.check(document, point, source, expected, observed, stage, inputs)

    check("bee prefix including النحل", 16, sum(map(len, words[68][:bee + 1])),
          "token endpoint", f"{' '.join(words[68][:bee + 1])} · before target {sum(map(len, words[68][:bee]))}")
    check("base letters in 16:68", 54, base_lengths[68], "letter count", letters(chapter[68]))
    alphabet = sorted(set(alphabet_letters(chapter[68])))
    check("distinct alphabet letters in 16:68 after folding", 16, len(alphabet), "letter equivalence",
          f"base {len(set(letters(chapter[68])))} · alif only {len(set(letters(chapter[68], unify_alif=True)))} · folded {series(alphabet)}")
    check("numbered verses", 128, len(chapter), "verse numbering", "native chapter 16")
    check("words in final verse", 8, size[128], "word count", " / ".join(words[128]))
    check("chapter length divided by final-verse words", 16, Fraction(len(chapter), size[128]),
          "arithmetic", f"{len(chapter)} / {size[128]}")
    check("base letters in final verse", 32, base_lengths[128], "letter count", letters(chapter[128]))
    check("final verse number multiplied by its base letters", 4096, 128 * base_lengths[128], "arithmetic", f"128 × {base_lengths[128]}")
    check("words in 16:68", 13, size[68], "word count", " / ".join(words[68]))
    ordinal = sum(size[v] for v in range(1, 68)) + bee + 1
    check("word position of النحل", 884, ordinal, "word order", f"{sum(size[v] for v in range(1, 68))} plus {bee + 1}")
    check("verse 68 times its word count", 884, 68 * size[68], "arithmetic", f"68 × {size[68]}")
    check("chapters with verse 16", 85, len(sixteenths), "verse selection", series(c for c, _ in sixteenths))
    for c, expected in ((2, 11), (3, 11), (4, 14)):
        check(f"words in {c}:16", expected, len(tokens(sixteenths[c, 16])), "word count",
              series(tokens(sixteenths[c, 16])))
    sixteenth_words = sum(len(tokens(line)) for line in sixteenths.values())
    check("words across all verse-16 rows", 884, sixteenth_words, "word boundaries", "sum of written word counts in the selected rows")
    for label, rows in (("all sixteenth verses", sixteenths), ("16:1–68", prefix)):
        base = sum(len(letters(t)) for t in rows.values())
        repaired = sum(len(letters(restore_hamza(t))) for t in rows.values())
        sites = series(f"{c}:{v}" for (c, v), t in rows.items() if len(letters(restore_hamza(t))) > len(letters(t)))
        check(f"letters in {label}, baseline", 3769, base, "Unicode letter filter", f"affected verses {sites}")
        check(f"letters in {label}, preserve printed hamza", 3769, repaired, "Unicode letter filter", f"{base} + {repaired - base} · {sites}")
    check("words in chapter 16", 1844, sum(size.values()), "word count", "all numbered verses of chapter 16")
    check("four-term sum", 4104, 16 * len(sixteenths) + sixteenth_words + 16 + sum(size.values()),
          "arithmetic", f"16 × {len(sixteenths)} + {sixteenth_words} + 16 + {sum(size.values())}")
    check("Abjad of 16:68", 4104, abjad(chapter[68]), "Abjad", letters(chapter[68]))
    chosen = [v for v in chapter if v % 16 == 0]
    check("verse numbers divisible by 16 inside chapter", "16, 32, 48, 64, 80, 96, 112, 128",
          series(chosen), "verse selection", "native verse number modulo 16")
    check("words in those verses", 119, sum(size[v] for v in chosen), "word count", series(size[v] for v in chosen))
    for text in ("نحل", "النحل"):
        check(f"Abjad of {text}", 119, abjad(text), "word spelling", text)
    prefix_multiple = [row for c in range(1, 17) for row in chapters[c] if row.native_verse % 16 == 0]
    check("verse numbers divisible by 16 through 16:128", 119, len(prefix_multiple), "native verse numbering",
          series(Counter(r.chapter for r in prefix_multiple).items()))

    nahl_website(check, chapter, words, size, base_lengths)

    traced = sixteenths | {(16, v): raw for v, raw in chapter.items()}
    for (c, v), raw in sorted(traced.items()):
        restored = restore_hamza(raw)
        evidence.append((source, f"{c}:{v}", raw, len(tokens(raw)), len(letters(raw)), len(letters(restored)),
                         abjad(raw), abjad(restored), abjad(raw.translate(HAMZA_CARRIERS)),
                         abjad(restored.translate(HAMZA_CARRIERS))))


def nahl_website(check, chapter, words, size, base_lengths):
    def site(point, expected, observed, stage, inputs):
        check(point, expected, observed, stage, inputs, "Nahl-site")

    for name, values in (("words", size), ("letters", base_lengths)):
        low, high = min(values.values()), max(values.values())
        site(f"shortest verse by {name}", "16", series(v for v, n in values.items() if n == low), "verse ranking", f"minimum {low}")
        site(f"longest verse by {name}", "92", series(v for v, n in values.items() if n == high), "verse ranking", f"maximum {high}")
    site("letters in 16:92", 128, base_lengths[92], "letter count", letters(chapter[92]))
    site("words in 16:92", 32, size[92], "word count", series(words[92]))
    absent = sorted(set(ALPHABET) - set(alphabet_letters(chapter[16])))
    site("absent letters in 16:16", 16, len(absent), "letter equivalence", series(absent))
    bee_words = size[68] + size[69]
    site("words in 16:68–69", 37, bee_words, "word count", f"{size[68]} + {size[69]}")
    site("concatenate word count with final verse number", 3769, int(f"{bee_words}69"), "concatenation", f"{bee_words}, 69")
    for index, printed, expected in ((4, "الزرع", "5 / 11 / 16"), (5, "الزيتون", "7 / 9 / 16"),
                                     (6, "النخل", "6 / 10 / 16"), (7, "الأعناب", "6 / 10 / 16"),
                                     (10, "الثمرت", "6 / 10 / 16")):
        for kind, text in (("printed label", printed), ("verse form", words[11][index - 1].removeprefix("و"))):
            scored = abjad(text)
            digits = sum(int(digit) for digit in str(scored))
            site(f"16:11 plant {index}, {kind}, letters / digit sum / total", expected,
                 f"{len(text)} / {digits} / {len(text) + digits}", "word spelling and Abjad", f"{text} · Abjad {scored}")
    site("Abjad of الزرع", 308, abjad(words[11][3]), "Abjad", words[11][3])
    final_product = size[128] * base_lengths[128]
    site("final-verse word count times letter count", 256, final_product, "arithmetic", f"{size[128]} × {base_lengths[128]}")
    for divisor, expected in ((16, 16), (2, 128)):
        site(f"final-verse product divided by {divisor}", expected, Fraction(final_product, divisor),
             "arithmetic", f"{final_product} / {divisor}")
    exact = [v for v, n in size.items() if n == 16]
    site("all verses of exactly 16 words", "11, 103", series(exact), "verse selection", "first and last agree with the page")
    multiples = [v for v, n in size.items() if n % 16 == 0]
    sum_verses = sum(multiples)
    site("verses with counts divisible by 16", series(WORD_MULTIPLES), series(multiples), "verse selection",
         series((v, size[v]) for v in multiples))
    site("sum of verse numbers with word counts divisible by 16", 441, sum_verses, "arithmetic", series(multiples))
    site("sum of those verse numbers plus number of entries", 448, sum_verses + len(multiples), "arithmetic", str(len(multiples)))
    for v, expected in ABJAD_CARD_WORDS.items():
        site(f"16:{v} words in the Abjad card", expected, size[v], "written word count", series(words[v]))

    for label, prepare in (("baseline", str), ("recover hamza and score seated hamza as alif",
                                             lambda text: restore_hamza(text).translate(HAMZA_CARRIERS))):
        scores = {v: abjad(prepare(line)) for v, line in chapter.items()}
        selected = [v for v, value in scores.items() if value % 16 == 0]
        for v, expected in PUBLISHED_ABJAD.items():
            site(f"16:{v} Abjad · {label}", expected, scores[v], "letter valuation", letters(prepare(chapter[v])))
        selected_words = sum(size[v] for v in selected)
        score_sum = sum(scores[v] for v in selected)
        site(f"Abjad-divisible verse list · {label}", series(PUBLISHED_ABJAD), series(selected), "Abjad then verse selection",
             series(scores[v] for v in selected))
        site(f"Abjad-divisible word total · {label}", 87, selected_words, "verse selection then word count",
             series(size[v] for v in selected))
        site(f"Abjad-divisible score sum · {label}", 28432, score_sum, "arithmetic", series(scores[v] for v in selected))
        site(f"Abjad-divisible score sum divided by 16 · {label}", 1777, score_sum // 16, "arithmetic", f"{score_sum} / 16")
        site(f"verse-number sum plus Abjad-divisible words · {label}", 528, sum_verses + selected_words,
             "arithmetic", f"{sum_verses} + {selected_words}")


def metadata_checks(audit, metadata, initial_sizes):
    titles = {int(row.attrib["index"]): row.attrib["name"] for row in metadata.findall("suras/sura")}
    named = [c for c, name in titles.items() if "ط" in name]
    opening = sorted({r.chapter for r in find(tags=("INL",)) if r.verse == 1 and r.form.startswith("T")})
    for point, expected, observed, detail in (
        ("chapter names containing ṭāʾ", "20, 35, 52, 65, 82, 83, 86", series(named), "Tanzil chapter titles"),
        ("disjoint openings starting with ṭāʾ", "20, 26, 27, 28", series(opening), "Corpus INL tags"),
        ("first member of both groups", 20, min(set(named) & set(opening)), "group intersection"),
        ("title count times opening count", 28, len(named) * len(opening), f"{len(named)} × {len(opening)}"),
        ("alphabet position compared with squared opening count", 16, ALPHABET.index("ط") + 1, f"{len(opening)}²"),
    ):
        audit.check("Ta-site", point, "Tanzil metadata and Quranic Arabic Corpus", expected, observed,
                    "metadata or arithmetic", detail)
    starts = [row.attrib["aya"] for row in metadata.findall("rukus/ruku") if row.attrib["sura"] == "16"]
    audit.check("Nahl-site", "rukūʿ starts", "Tanzil metadata", 16, len(starts), "section metadata", series(starts))
    primes = [n for n in range(2, 104) if all(n % d for d in range(2, isqrt(n) + 1))]
    ranks = [primes.index(n) + 1 for n in (11, 103)]
    honey = [ALPHABET.index(letter) + 1 for letter in "عسل"]
    for point, expected, observed, detail in (
        ("ranks of 11 and 103", "5, 27", series(ranks), "prime order"),
        ("sum of prime ranks", 32, sum(ranks), series(ranks)),
        ("11 and 103 sum to the chapter count", len(titles), 11 + 103, series((11, 103))),
        ("alphabet positions in عسل", "18, 12, 23", series(honey), ALPHABET),
        ("sum of positions in عسل", 53, sum(honey), series(honey)),
        ("prime rank of that sum", 16, primes.index(sum(honey)) + 1, "primes up to 103"),
    ):
        audit.check("Nahl-site", point, "Arabic alphabet and integer arithmetic", expected, observed, "arithmetic", detail)
    require(len(initial_sizes) == 29, "Unexpected initial-bearing chapter count")


def whole_chapter_check(audit, source, count_rows, names, standard):
    eligible, equal, triple = [], [], []
    verse_refs = list(count_rows)
    for c in names:
        local = [ref for ref in verse_refs if ref[0] == c and ref[1] % c == 0]
        if not local:
            continue
        eligible.append(c)
        words = sum(count_rows[ref] for ref in local)
        prefix = sum(chapter <= c and verse % c == 0 for chapter, verse in verse_refs)
        if c == 16:
            audit.check("Whole text", "chapter 16 word and prefix counts", source,
                        "119, 119" if standard else "119, 118", series((words, prefix)),
                        "native verse enumeration", series(count_rows[ref] for ref in local))
        if words == prefix:
            equal.append(c)
            if words == abjad(names[c]):
                triple.append(c)
    for point, expected, observed in (("eligible chapters", 48, len(eligible)),
                                      ("word-count and prefix-count matches", "16" if standard else "none", series(equal)),
                                      ("matches also agreeing with Abjad of title", "16" if standard else "none", series(triple))):
        audit.check("Whole text", point, source, expected, observed, "native verse enumeration",
                    "direct scan of chapter and verse IDs")


def center_check(audit, source, bodies, mappings, initial_sizes, normalize, mode):
    initial_left = dict(initial_sizes)
    by_verse = {ref: normalize(text) for ref, text in bodies.items()}
    total = Counter("".join(by_verse.values()))
    seen = Counter()
    centers, even = [], []
    ta_in_verse = {}
    for (c, v), text in by_verse.items():
        if mode == "base":
            ta_in_verse[c, v] = text.count("ط")
        for i, char in enumerate(text, 1):
            seen[char] += 1
            if initial_left.get(c, 0):
                initial_left[c] -= 1
                distance = 2 * seen[char] - total[char] - 1
                hit = f"{char} at {c}:{v}:{i}"
                if distance == 0:
                    centers.append(hit)
                if abs(distance) == 1:
                    even.append(hit)
    choices = mode + " normalization · cumulative rank checked at each initial"
    audit.check("Whole text", f"unique single medians · {mode}", source, "ط at 20:1:1",
                series(centers), "rank arithmetic", choices)
    audit.check("Whole text", f"even middle positions · {mode}", source, "none", series(even), "rank arithmetic", choices)
    if mode == "base":
        maximum = max(ta_in_verse.values())
        native = [ref for ref, amount in ta_in_verse.items() if amount == maximum]
        aligned = sorted({(c, hafs) for c, v in native for hafs in mappings[c, v]})
        for point, expected, observed in (
            ("total ṭāʾ", 1273, total["ط"]),
            ("ṭāʾ before 20:1", 636, sum(n for ref, n in ta_in_verse.items() if ref < (20, 1))),
            ("ṭāʾ after the first letter of 20:1", 636, sum(n for ref, n in ta_in_verse.items() if ref >= (20, 1)) - 1),
            ("ṭāʾ inside chapter 20", 28, sum(n for (c, _), n in ta_in_verse.items() if c == 20)),
            ("greatest verse frequency", 4, maximum),
            ("verses reaching that frequency aligned to Ḥafṣ", "5:5, 5:6, 24:21, 24:26",
             series(f"{c}:{v}" for c, v in aligned)),
        ):
            audit.check("Ta-site", point, source, expected, observed, "letter tally and numbering",
                        "native maximum coordinates " + series(f"{c}:{v}" for c, v in native))


def main():
    audit = Trace()
    metadata = tanzil_metadata()
    names = {int(row.attrib["index"]): row.attrib["name"] for row in metadata.findall("suras/sura")}
    initial_sizes = Counter()
    for row in find(tags=("INL",)):
        initial_sizes[row.chapter] += sum(char.isascii() and char.isalpha() for char in row.form)
    metadata_checks(audit, metadata, initial_sizes)
    bees = tuple(find("n~aHol"))
    audit.check("Nahl", "bee lemma coordinates", "Quranic Arabic Corpus", "16:68:4",
                series(":".join(map(str, r.ref)) for r in bees), "morphology", series(r.form for r in bees))
    expected_fatiha = fatiha_expected()
    baqarah_evidence, fatiha_evidence, nahl_evidence = [], [], []
    for source, reading in reading_inputs():
        chapters = {c: list(verses) for c, verses in groupby(reading, key=lambda row: row.chapter)}
        baqarah(audit, source, chapters, baqarah_evidence)
        fatiha(audit, source, chapters[1], expected_fatiha, fatiha_evidence)
        if source in BASE_EDITIONS:
            nahl(audit, source, chapters, nahl_evidence)
        bodies = {(row.chapter, row.native_verse): body(row) for row in reading}
        mappings = {(row.chapter, row.native_verse): row.hafs_verses for row in reading}
        standard = all(row.hafs_verses == (row.native_verse,) for row in reading)
        whole_chapter_check(audit, source, {ref: len(tokens(text)) for ref, text in bodies.items()}, names, standard)
        center_check(audit, source, bodies, mappings, initial_sizes, letters, "base")
        center_check(audit, source, bodies, mappings, initial_sizes,
                     lambda text: letters(text, unify_alif=True).translate(CENTER_FOLD), "folded")
    corpus = Counter(ref[:2] for ref in {row.ref for row in annotations()})
    whole_chapter_check(audit, "Quranic Arabic Corpus", corpus, names, True)
    table("baqarah-types.tsv", ("source", "base_word", "left_with_heading", "left_numbered_body", "right",
                               "matches_with_heading", "matches_in_body"), baqarah_evidence)
    table("fatiha-verse-inputs.tsv", ("source", "native_verse", "hafs_mapping", "written_text", "base_text",
                                     "letter_count", "abjad"), fatiha_evidence)
    table("nahl-verse-inputs.tsv", ("edition", "reference", "written_text", "words", "base_letters",
                                   "letters_with_printed_hamza", "base_abjad", "restored_abjad",
                                   "alif_carriers_abjad", "restored_and_alif_carriers_abjad"), nahl_evidence)
    audit.save()


if __name__ == "__main__":
    main()
