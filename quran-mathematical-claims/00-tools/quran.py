"""Shared readers and report helpers for the numbered claim verifiers."""

import csv
import hashlib
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "01-land-and-sea" / "sources"
EDITIONS = {
    "Uthmani": "quran-uthmani-1.0.2.txt",
    "Simple Plain": "quran-simple-plain-1.1.txt",
}
ORTHOGRAPHY = str.maketrans({"ٱ": "ا", "ـ": None, "ۥ": None, "ۦ": None})
ALIF_UNIFIED = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا"})


def require(condition, message):
    if not condition:
        raise ValueError(message)


@cache
def check_sources():
    hashes = {}
    for row in (SOURCES / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = row.split("  ", 1)
        hashes[name] = digest
    names = {*EDITIONS.values(), "quranic-corpus-morphology-0.4.txt"}
    require(set(hashes) == names, "Unexpected source checksum manifest")
    for name, expected in hashes.items():
        actual = hashlib.sha256((SOURCES / name).read_bytes()).hexdigest()
        require(actual == expected, f"Source SHA-256 mismatch for {name}")


def letters(text, *, unify_alif=False):
    """Base written letters. Shadda and superscript alif add no letters."""
    text = unicodedata.normalize("NFC", text).translate(ORTHOGRAPHY)
    if unify_alif:
        text = text.translate(ALIF_UNIFIED)
    return "".join(ch for ch in text if ch.isalpha())


def tokens(verse, *, mode="letters"):
    if mode == "letters":
        return [value for word in verse.split() if (value := letters(word))]
    if mode == "written":
        return [unicodedata.normalize("NFC", word) for word in verse.split() if letters(word)]
    raise ValueError(f"Unknown tokenization mode {mode}")


@cache
def scripture(edition):
    check_sources()
    verses = {}
    for line in (SOURCES / EDITIONS[edition]).read_text(encoding="utf-8").splitlines():
        if not line[:1].isdigit():
            continue
        chapter, verse, arabic = line.split("|", 2)
        c, v = int(chapter), int(verse)
        lines = verses.setdefault(c, {})
        require(v == len(lines) + 1, f"Unexpected verse sequence at {c}:{v}")
        lines[v] = arabic
    require(list(verses) == list(range(1, 115)) and sum(map(len, verses.values())) == 6236,
            f"Unexpected verse coverage in {edition}")
    return verses


@dataclass(frozen=True)
class Annotation:
    chapter: int
    verse: int
    word: int
    form: str
    lemma: str
    root: str
    tag: str
    features: frozenset
    definite: bool
    # This legacy flag detects an attached pronoun. Its function depends on the host.
    possessive: bool

    @property
    def ref(self):
        return self.chapter, self.verse, self.word


@cache
def annotations():
    check_sources()
    words = defaultdict(list)
    source = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with source.open(encoding="utf-8") as rows:
        for line in rows:
            if line.startswith("("):
                key, form, tag, features = line.rstrip("\n").split("\t")
                c, v, w, part = map(int, key[1:-1].split(":"))
                parts = words[c, v, w]
                require(part == len(parts) + 1, f"Unexpected segment position {key}")
                parts.append((form, tag, frozenset(features.split("|"))))
    require(len(words) == 77429 and sum(map(len, words.values())) == 128219,
            "Unexpected morphology coverage")
    verses = {(c, v) for c, v, _ in words}
    expected = {(c, v) for c, lines in scripture("Uthmani").items() for v in lines}
    require(verses == expected, "Morphology verse IDs do not align with scripture")
    result = []
    for ref, segments in sorted(words.items()):
        written = "".join(form for form, _, _ in segments)
        definite = any("Al+" in attrs for _, _, attrs in segments)
        possessive = any("SUFFIX" in attrs and any(attr.startswith("PRON:") for attr in attrs)
                         for _, _, attrs in segments)
        for _, tag, attrs in segments:
            if "STEM" in attrs:
                fields = dict(attr.split(":", 1) for attr in attrs if ":" in attr)
                result.append(Annotation(*ref, written, fields.get("LEM", ""), fields.get("ROOT", ""),
                                         tag, attrs, definite, possessive))
    return tuple(result)


def find(*lemmas, tags=(), features=(), definite=None, possessive=None, root=None):
    return tuple(row for row in annotations()
                 if (not lemmas or row.lemma in lemmas)
                 and (not tags or row.tag in tags)
                 and all(feature in row.features for feature in features)
                 and (definite is None or row.definite == definite)
                 and (possessive is None or row.possessive == possessive)
                 and (root is None or row.root == root))


@cache
def basmala(edition):
    return tuple(tokens(scripture(edition)[1][1]))


def has_heading(edition, chapter):
    return chapter != 1 and tuple(tokens(scripture(edition)[chapter][1])[:4]) == basmala(edition)


@cache
def verse_body(edition, chapter, verse):
    arabic = scripture(edition)[chapter][verse]
    if verse == 1 and has_heading(edition, chapter):
        words = tokens(arabic, mode="written")
        return " ".join(words[len(basmala(edition)):])
    return arabic


def abjad(text):
    alphabet = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
    values = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90,
              100, 200, 300, 400, 500, 600, 700, 800, 900, 1000)
    table = dict(zip(alphabet, values))
    substitutions = str.maketrans({"ى": "ي", "ة": "ه", "ئ": "ي", "ؤ": "و", "ء": "ا"})
    return sum(table[char] for char in letters(text, unify_alif=True).translate(substitutions))


def exact(edition, *forms):
    target = frozenset(map(letters, forms))
    return [(c, v, index, word)
            for c, verses in scripture(edition).items()
            for v in verses
            for index, word in enumerate(tokens(verse_body(edition, c, v)), 1)
            if word in target]


class Audit:
    def __init__(self, verifier):
        self.folder = Path(verifier).resolve().parent
        self.rows = []
        self.hits = []

    def measure(self, rule, actual, expected=None):
        status = "Comparison" if expected is None else ("Matches" if actual == expected else "Differs")
        self.rows.append((rule, expected, actual, status))
        return actual

    def words(self, rule, matches, expected=None):
        refs = {row.ref: row for row in matches}
        self.hits.extend((rule, "Corpus v0.4", *ref, row.form, row.lemma) for ref, row in refs.items())
        return self.measure(rule, len(refs), expected)

    def spellings(self, *forms):
        for edition in EDITIONS:
            matches = exact(edition, *forms)
            label = f"{edition} standalone {' / '.join(forms)}"
            self.hits.extend((label, edition, c, v, w, word, "") for c, v, w, word in matches)
            self.measure(label, len(matches))

    def save(self):
        require(bool(self.rows), "No checks were run")
        lines = [
            "# Computed results", "",
            "| Rule | Claim | Observed | Outcome |",
            "|---|---:|---:|---|",
        ]
        for label, expected, actual, status in self.rows:
            expected = "—" if expected is None else expected
            lines.append(f"| {label} | {expected} | {actual} | {status} |")
        lines.append("")
        (self.folder / "results.md").write_text("\n".join(lines), encoding="utf-8")
        if self.hits:
            with (self.folder / "occurrences.tsv").open("w", newline="", encoding="utf-8") as output:
                writer = csv.writer(output, delimiter="\t", lineterminator="\n")
                writer.writerow(("rule", "source", "chapter", "verse", "word", "form", "lemma"))
                writer.writerows(self.hits)
        return self.rows


def ordinals(edition):
    """Map each numbered verse to its one-based position in reading order."""
    return {
        ref: position
        for position, ref in enumerate(
            ((chapter, verse) for chapter, verses in scripture(edition).items() for verse in verses), 1
        )
    }


def verse_gap(audit, first, last, expected, *, inclusive=False):
    """Report both endpoint conventions and compare the published one."""
    left = ":".join(map(str, first))
    right = ":".join(map(str, last))
    for edition in EDITIONS:
        order = ordinals(edition)
        distance = order[last] - order[first]
        audit.measure(f"{edition}: {left} to {right}, excluding both endpoints",
                      distance - 1, expected if not inclusive else None)
        audit.measure(f"{edition}: {left} to {right}, including both endpoints",
                      distance + 1, expected if inclusive else None)
