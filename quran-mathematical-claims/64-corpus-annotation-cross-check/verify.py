"""Compare grammatical selections in two coordinate-addressed Corpus exports."""

import csv
import hashlib
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, SOURCES, check_sources, require

FOLDER = Path(__file__).resolve().parent
V04 = SOURCES / "quranic-corpus-morphology-0.4.txt"
V05 = FOLDER / "sources" / "quranic-corpus-morphology-0.5.csv"
V05_SHA256 = "053e11580935cef5c8cf3d8636183b3644e831da8c6b04220dab6d95f869a00b"
ROLES = {"STEM", "PREFIX", "SUFFIX"}


@dataclass(frozen=True)
class Segment:
    form: str
    tag: str
    encoded: str

    @property
    def role(self):
        return self.encoded.partition("|")[0]


@dataclass(frozen=True)
class Stem:
    ref: tuple[int, int, int]
    tag: str
    lemma: str
    root: str
    features: frozenset[str]
    article: bool
    nominal_pronoun_suffix: bool


def coordinates(location):
    ref = tuple(map(int, location[1:-1].split(":")))
    require(len(ref) == 4, f"Malformed location {location}")
    return ref


def read_exports():
    check_sources()
    require(hashlib.sha256(V05.read_bytes()).hexdigest() == V05_SHA256, "v0.5 source hash differs")
    old = {}
    new = {}
    with V04.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("("):
                location, form, tag, annotation = line.rstrip("\n").split("\t")
                ref = coordinates(location)
                require(ref not in old, f"Duplicate v0.4 coordinate {location}")
                old[ref] = Segment(form, tag, annotation)
    with V05.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader((line for line in stream if line[:1].isdigit()), delimiter="\t", strict=True)
        for identifier, location, chapter, verse, word, segment, form, tag, annotation in reader:
            ref = coordinates(location)
            numeric = tuple(map(int, (chapter, verse, word, segment)))
            require(ref == numeric and ref not in new, f"Invalid v0.5 coordinate {location}")
            require(int(identifier) == sum(n * 1000**i for i, n in enumerate(reversed(ref))),
                    f"Unexpected v0.5 row ID at {location}")
            new[ref] = Segment(form, tag, annotation)
    require(old.keys() == new.keys(), "The exports do not share the same segment coordinates")
    return old, new


def stems(export):
    words = defaultdict(list)
    for ref, segment in export.items():
        words[ref[:3]].append(segment)

    collected = []
    for ref, segments in words.items():
        feature_sets = [frozenset(segment.encoded.split("|")) for segment in segments]
        article = any("Al+" in features for features in feature_sets)
        pronoun_suffix = any("SUFFIX" in features and any(f.startswith("PRON:") for f in features)
                             for features in feature_sets)
        for segment, features in zip(segments, feature_sets):
            if segment.role != "STEM":
                continue
            values = dict(f.split(":", 1) for f in features if ":" in f)
            collected.append(Stem(ref, segment.tag, values.get("LEM", ""), values.get("ROOT", ""),
                                  features, article,
                                  segment.tag in {"N", "ADJ", "PN", "T", "LOC"} and pronoun_suffix))
    return collected


def selection(annotations, *, lemma=None, root=None, tag=None, features=(), article=None, no_possessive=False):
    return {
        row.ref for row in annotations
        if (lemma is None or row.lemma in lemma)
        and (root is None or row.root == root)
        and (tag is None or row.tag == tag)
        and all(feature in row.features for feature in features)
        and (article is None or row.article == article)
        and (not no_possessive or not row.nominal_pronoun_suffix)
    }


def write_differences(old, new):
    with (FOLDER / "segment-differences.tsv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("chapter", "verse", "word", "segment", "v0.4 form", "v0.4 tag",
                         "v0.4 features", "v0.5 form", "v0.5 tag", "v0.5 features"))
        for ref, before in old.items():
            after = new[ref]
            if before != after:
                writer.writerow((*ref, before.form, before.tag, before.encoded,
                                 after.form, after.tag, after.encoded))


def main():
    old, new = read_exports()
    old_stems, new_stems = stems(old), stems(new)
    audit = Audit(__file__)
    audit.measure("Shared segment coordinates, both exports", len(old), 128219)
    audit.measure("Shared word coordinates, both exports", len({ref[:3] for ref in old}), 77429)
    audit.measure("Rows with a different decoded form, tag or feature string",
                  sum(row != new[ref] for ref, row in old.items()))
    audit.measure("v0.4 rows with unrecognized structural role", sum(row.role not in ROLES for row in old.values()))
    audit.measure("v0.5 mirror rows with unrecognized structural role",
                  sum(row.role not in ROLES for row in new.values()))
    audit.measure("v0.4 distinct words with a STEM record", len({row.ref for row in old_stems}))
    audit.measure("v0.5 mirror distinct words with a STEM record", len({row.ref for row in new_stems}))
    queries = (
        ("Singular yawm", {"lemma": ("yawom",), "features": ("M",)}),
        ("Singular yawm with no recognized pronominal suffix",
         {"lemma": ("yawom",), "features": ("M",), "no_possessive": True}),
        ("Definite singular bar~", {"lemma": ("bar~",), "features": ("M",), "article": True}),
        ("Genitive definite singular bar~",
         {"lemma": ("bar~",), "features": ("M", "GEN"), "article": True}),
        ("Definite singular baḥr", {"lemma": ("baHor",), "features": ("M",), "article": True}),
        ("Genitive definite singular baḥr",
         {"lemma": ("baHor",), "features": ("M", "GEN"), "article": True}),
        ("Singular shahr", {"lemma": ("$ahor",), "features": ("M",)}),
        ("Adam proper name", {"lemma": ("A^dam",), "tag": "PN"}),
        ("Jesus proper name", {"lemma": ("EiysaY",), "tag": "PN"}),
        ("Malak lemma", {"lemma": ("malak",)}),
        ("Shayṭān lemma", {"lemma": ("$ayoTa`n",)}),
        ("Definite dunyā lemma", {"lemma": ("d~unoyaA",), "article": True}),
        ("Definite feminine singular ākhirah",
         {"lemma": ("A^xir",), "article": True, "features": ("FS",)}),
        ("Life noun lemma", {"lemma": ("Hayaw`p",), "tag": "N"}),
        ("Death noun lemma", {"lemma": ("mawot",), "tag": "N"}),
        ("Grammatical singular rajul", {"lemma": ("rajul",), "features": ("M",)}),
        ("Grammatical singular imraʾah", {"lemma": ("{mora>at",), "features": ("F",)}),
        ("Feminine plural ṣalāh noun lemma", {"lemma": ("Salaw`p",), "features": ("FP",)}),
        ("Qul imperative", {"lemma": ("qaAla",), "features": ("IMPV", "2MS")}),
        ("Qālū perfect", {"lemma": ("qaAla",), "features": ("PERF", "3MP")}),
        ("Iblīs proper name", {"lemma": ("<iboliys",), "tag": "PN"}),
        ("First-person imperfect form-I refuge verb",
         {"lemma": ("Eu*o",), "features": ("1S", "IMPF")}),
        ("Allah proper-name lemma", {"lemma": ("{ll~ah",), "tag": "PN"}),
        ("Raḥīm lemma", {"lemma": ("r~aHiym",)}),
        ("Zakāh noun lemma", {"lemma": ("zakaw`p",), "tag": "N"}),
        ("Blessing root", {"root": "brk"}),
        ("Rasūl noun lemma", {"lemma": ("rasuwl",), "tag": "N"}),
        ("All R-S-L root stems", {"root": "rsl"}),
        ("Initial-letter tag", {"tag": "INL"}),
    )
    with (FOLDER / "rule-coordinate-differences.tsv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("rule", "chapter", "verse", "word", "present only in"))
        for label, arguments in queries:
            earlier = selection(old_stems, **arguments)
            later = selection(new_stems, **arguments)
            audit.measure(f"{label}: v0.4 and v0.5 mirror totals", f"{len(earlier)} and {len(later)}")
            audit.measure(f"{label}: word coordinates in only one export", len(earlier ^ later), 0)
            for version, difference in (("v0.4", earlier - later), ("v0.5 mirror", later - earlier)):
                writer.writerows((label, *ref, version) for ref in sorted(difference))
    write_differences(old, new)
    audit.save()


if __name__ == "__main__":
    main()
