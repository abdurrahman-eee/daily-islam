"""Verify the Quran land/sea word-count claim from the bundled source files."""

import csv
import hashlib
import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCES = BASE / "sources"
RESULTS = BASE / "results"
CORPUS = "quranic-corpus-morphology-0.4.txt"
TEXTS = ("quran-uthmani-1.0.2.txt", "quran-simple-plain-1.1.txt")
DIVINE_BARR = (52, 28, 8)
ROOTS = {"brr", "bHr", "ArD", "ybs", "ymm"}
ORTHOGRAPHY = str.maketrans({"ٱ": "ا", "ـ": None, "ۥ": None, "ۦ": None})


@dataclass(frozen=True)
class Segment:
    form: str
    tag: str
    features: tuple[str, ...]

    def value(self, name):
        prefix = name + ":"
        return next((field[len(prefix):] for field in self.features if field.startswith(prefix)), "")


def read_corpus():
    words = defaultdict(list)
    segment_count = 0
    for line in (SOURCES / CORPUS).read_text(encoding="utf-8").splitlines():
        if not line.startswith("("):
            continue
        location, form, tag, features = line.split("\t")
        chapter, verse, word, segment = map(int, location[1:-1].split(":"))
        parts = words[chapter, verse, word]
        if segment != len(parts) + 1:
            raise ValueError(f"Out-of-order corpus segment at {location}")
        parts.append(Segment(form, tag, tuple(features.split("|"))))
        segment_count += 1

    verse_ids = {(chapter, verse) for chapter, verse, _ in words}
    chapters = {chapter for chapter, _ in verse_ids}
    if (len(chapters), len(verse_ids), len(words), segment_count) != (114, 6236, 77429, 128219):
        raise ValueError("Unexpected Quranic Arabic Corpus coverage")
    return words, verse_ids, segment_count


def classify(stem, definite, location):
    lemma = stem.value("LEM")
    if lemma == "bar~":
        if definite and "M" in stem.features and stem.tag == "N":
            return "barr_divine" if location == DIVINE_BARR else "barr_land"
        return "barr_other"
    if lemma == "baHor":
        if "MD" in stem.features:
            return "bahr_dual"
        if "MP" in stem.features:
            return "bahr_plural"
        return "bahr_definite" if definite else "bahr_indefinite"
    return {
        "bir~": "birr",
        ">aroD": "ard",
        "yabas": "yabas",
        "yaAbis": "yabis",
        "yam~": "yamm",
    }.get(lemma, stem.value("ROOT") + "_other")


def corpus_counts(words):
    groups = defaultdict(list)
    verse_forms = defaultdict(Counter)
    evidence = []
    for location, parts in sorted(words.items()):
        definite = any("Al+" in part.features for part in parts)
        form = "".join(part.form for part in parts)
        verse_id = location[:2]
        for stem in parts:
            root = stem.value("ROOT")
            if root not in ROOTS:
                continue
            group = classify(stem, definite, location)
            groups[group].append(location)
            evidence.append((*location, form, root, stem.value("LEM"), definite, group,
                             "|".join(stem.features)))

            if group in {"barr_land", "barr_divine", "bahr_indefinite", "bahr_dual",
                         "bahr_plural", "yabas"}:
                verse_forms[group][verse_id] += 1
            if group == "birr" and form.startswith("{lo"):
                verse_forms["bare_birr"][verse_id] += 1
            if group == "bahr_definite":
                if form.startswith("{lo"):
                    verse_forms["bare_bahr"][verse_id] += 1
                elif form.startswith("wa{lo"):
                    verse_forms["wa_bahr"][verse_id] += 1
                else:
                    raise ValueError(f"Unexpected al-baḥr clitic at {location}")
    return groups, verse_forms, evidence


def text_bucket(token, verse_id):
    # Remove marks for indexing, but retain the original vowels to distinguish
    # al-barr (fatḥa on bāʾ) from al-birr (kasra on bāʾ).
    letters = "".join(c for c in token.translate(ORTHOGRAPHY) if c.isalpha())
    if letters == "البر":
        vowel = re.search(r"ب([َِ])", token)
        if vowel is None:
            raise ValueError(f"Unvocalized al-br at {verse_id}")
        if vowel[1] == "ِ":
            return "bare_birr"
        return "barr_divine" if verse_id == DIVINE_BARR[:2] else "barr_land"
    return {
        "البحر": "bare_bahr",
        "والبحر": "wa_bahr",
        "بحر": "bahr_indefinite",
        "البحرين": "bahr_dual",
        "البحران": "bahr_dual",
        "البحار": "bahr_plural",
        "أبحر": "bahr_plural",
        "يبسا": "yabas",
    }.get(letters)


def read_text(filename):
    verses = set()
    forms = defaultdict(Counter)
    for line in (SOURCES / filename).read_text(encoding="utf-8").splitlines():
        if not line[:1].isdigit():
            continue
        chapter, verse, text = line.split("|", 2)
        verse_id = (int(chapter), int(verse))
        if verse_id in verses:
            raise ValueError(f"Duplicate verse {verse_id} in {filename}")
        verses.add(verse_id)
        for token in unicodedata.normalize("NFC", text).split():
            bucket = text_bucket(token, verse_id)
            if bucket:
                forms[bucket][verse_id] += 1
    return verses, forms


def percent(part, total):
    return f"{Decimal(part) * 100 / Decimal(total):.9f}%"


def write_results(groups, verse_forms, evidence, segment_count):
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "occurrences.tsv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("chapter", "verse", "word", "corpus_form_buckwalter", "root",
                         "lemma", "has_definite_article", "group", "stem_features"))
        writer.writerows(evidence)

    land = len(groups["barr_land"])
    divine = len(groups["barr_divine"])
    sea = len(groups["bahr_definite"])
    bare_sea = verse_forms["bare_bahr"].total()
    indefinite = len(groups["bahr_indefinite"])
    dual = len(groups["bahr_dual"])
    plural = len(groups["bahr_plural"])
    all_sea = sea + indefinite + dual + plural
    dry = len(groups["yabas"])
    pair_verses = sorted({ref[:2] for ref in groups["barr_land"]}
                         & {ref[:2] for ref in groups["bahr_definite"]})
    land_verses = len({ref[:2] for ref in groups["barr_land"] + groups["barr_divine"]})
    sea_verses = len({ref[:2] for ref in groups["bahr_definite"]})
    ratios = (
        ("Definite singular al-barr and al-baḥr, allowing attached wa-", land + divine, sea),
        ("Standalone spellings, with vowels distinguishing al-barr from al-birr", land + divine, bare_sea),
        ("Definite singular, with al-barr restricted to the land sense", land, sea),
        ("Land sense plus yabasan in 20:77, with definite singular sea", land + dry, sea),
        ("Land sense and all singular baḥr, including the indefinite form", land, sea + indefinite),
        ("Land sense and baḥr across all grammatical numbers", land, all_sea),
        ("Number of distinct verses per definite singular form", land_verses, sea_verses),
    )
    nominal_land = Fraction(land + divine, land + divine + sea)
    nominal_sea = 1 - nominal_land
    lines = [
        "# Verification results",
        "",
        f"The Quranic Arabic Corpus v0.4 supplied 114 chapters, 6,236 verses, "
        f"77,429 words and {segment_count:,} morphological segments. Both Tanzil "
        "files have the same 6,236 verse IDs. The Arabic spelling searches matched "
        "the corresponding corpus results verse by verse, including repetitions.",
        "",
        "| Counting rule | Land-side count | Sea-side count | Total | Land share | Sea share |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for label, left, right in ratios:
        total = left + right
        lines.append(f"| {label} | {left} | {right} | {total} | "
                     f"{percent(left, total)} | {percent(right, total)} |")
    lines.extend([
        "",
        f"The first row gives the exact fractions **{nominal_land}** and **{nominal_sea}**. "
        "The denominator is the sum of the selected counts, so the two shares add to 100%.",
        "",
        "## What changes the counts",
        "",
        f"- **al-barr** has {land} land uses and {divine} divine epithet in 52:28. "
        f"Ignoring the distinction between fatḥa and kasra gives "
        f"{land + divine + verse_forms['bare_birr'].total()} standalone matches for البر, "
        "because that spelling also includes al-birr (righteousness).",
        f"- **al-baḥr** has {bare_sea} standalone tokens and "
        f"{verse_forms['wa_bahr'].total()} with attached wa- (and/by). "
        f"The baḥr lemma adds {indefinite} indefinite singular, {dual} dual "
        f"and {plural} plural tokens across all forms. Verse 18:109 has two definite singular tokens.",
        f"- **Alternative vocabulary** includes the lemma arḍ (earth, ground or land) "
        f"with {len(groups['ard'])} tokens, and yamm (sea or river) with {len(groups['yamm'])}. "
        "Those counts include different senses within each lemma.",
        f"- **Shared verses** with land-sense al-barr and definite singular al-baḥr total "
        f"{len(pair_verses)} ({', '.join(f'{c}:{v}' for c, v in pair_verses)}).",
        "",
    ])
    (RESULTS / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Checked {len(TEXTS)} Arabic texts against the corpus by verse.")
    print(f"Forms: {land + divine} and {sea}. Land sense: {land} and {sea}.")
    print(f"Wrote {len(evidence)} annotated rows to results/occurrences.tsv.")


def check_hashes():
    for line in (SOURCES / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        expected, filename = line.split("  ", 1)
        if hashlib.sha256((SOURCES / filename).read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {filename}")


def main():
    check_hashes()
    words, verse_ids, segment_count = read_corpus()
    groups, verse_forms, evidence = corpus_counts(words)
    for filename in TEXTS:
        text_verses, text_forms = read_text(filename)
        if text_verses != verse_ids:
            raise ValueError(f"Verse IDs differ in {filename}")
        if text_forms != verse_forms:
            for group in sorted(set(text_forms) | set(verse_forms)):
                delta = text_forms[group].copy()
                delta.subtract(verse_forms[group])
                differences = {verse: count for verse, count in delta.items() if count}
                if differences:
                    print(f"{filename} {group}: {differences}")
            raise ValueError(f"Verse-level word counts differ in {filename}")
    write_results(groups, verse_forms, evidence, segment_count)


if __name__ == "__main__":
    main()
