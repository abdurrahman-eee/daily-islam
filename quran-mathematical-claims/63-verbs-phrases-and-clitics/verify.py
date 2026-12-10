"""Test verb inflection, attached segments and phrase grammar in the Quran."""

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, SOURCES, find, letters, scripture, tokens, verse_body


class Segment(NamedTuple):
    index: int
    form: str
    tag: str
    features: tuple[str, ...]


def segments_at(refs):
    """Keep the full segmentation for the selected Corpus word addresses."""
    segments = defaultdict(list)
    source = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with source.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.startswith("("):
                continue
            location, form, tag, attributes = line.rstrip("\n").split("\t")
            c, v, w, index = map(int, location[1:-1].split(":"))
            if (c, v, w) in refs:
                segments[c, v, w].append(Segment(index, form, tag, tuple(attributes.split("|"))))
    if set(segments) != refs:
        raise ValueError("Some selected Corpus word addresses lack segments")
    return segments


def segment_group(segments, kind):
    return tuple(segment for segment in segments if kind in segment.features)


def segment_label(segments, kind):
    segments = segment_group(segments, kind)
    return ", ".join(feature for segment in segments for feature in segment.features if feature != kind) or "none"


def record_segments(path, cohorts, segmentation):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("cohort", "chapter", "verse", "word", "segment", "segment_form", "tag", "features"))
        for name, refs in cohorts.items():
            for c, v, w in sorted(refs):
                for segment in segmentation[c, v, w]:
                    writer.writerow((name, c, v, w, segment.index, segment.form,
                                     segment.tag, "|".join(segment.features)))


def text_words(edition):
    for chapter, verses in scripture(edition).items():
        for verse in verses:
            for position, word in enumerate(tokens(verse_body(edition, chapter, verse), mode="written"), 1):
                yield chapter, verse, position, word


def add_text_matches(audit, rule, edition, hits, expected=None):
    audit.hits.extend((rule, edition, c, v, w, word, "") for c, v, w, word in hits)
    audit.measure(rule, len(hits), expected)


def verse_membership_differences(audit, rule, hits, corpus_refs):
    text = Counter(hit[:2] for hit in hits)
    corpus = Counter(ref[:2] for ref in corpus_refs)
    different = {ref for ref in text.keys() | corpus.keys() if text[ref] != corpus[ref]}
    audit.measure(rule, len(different))


def speech(audit, qul, qalu, segmentation):
    audit.words("Qul as a second-person masculine singular imperative of qāla", qul, 332)
    audit.words("Qālū as a third-person masculine plural perfect of qāla", qalu, 332)
    audit.words("Qāla across all imperative persons and numbers", find("qaAla", tags=("V",), features=("IMPV",)))
    feminine = find("qaAla", tags=("V",), features=("PERF", "3FP"))
    audit.words("Qālū and qālna, the masculine and feminine third-person plural perfects", qalu + feminine)
    for name, rows in (("Qul", qul), ("Qālū", qalu)):
        audit.measure(f"{name} distinct verses", len({row.ref[:2] for row in rows}))
        prefix_counts = Counter(segment_label(segmentation[row.ref], "PREFIX") for row in rows)
        for prefix, count in sorted(prefix_counts.items()):
            audit.measure(f"{name} with prefix feature {prefix}", count)
        suffix_counts = Counter(segment_label(segmentation[row.ref], "SUFFIX") for row in rows)
        for suffix, count in sorted(suffix_counts.items()):
            audit.measure(f"{name} with suffix feature {suffix}", count)


def refuge(audit, rows):
    audit.words("Iblīs as a proper name", find("<iboliys", tags=("PN",)), 11)
    audit.words("Aʿūdhu as the form-I first-person singular imperfect", rows, 11)
    audit.words("Form-I first-person singular perfect ʿudhtu", find("Eu*o", tags=("V",), features=("1S", "PERF")))
    audit.words("Form-I first-person singular across tenses",
                find("Eu*o", tags=("V",), features=("1S",)), 11)
    audit.words("Form-I third-person plural imperfect yaʿūdhūna",
                find("Eu*o", tags=("V",), features=("3MP", "IMPF")))
    audit.words("Form-IV first-person imperfect with object hā",
                find(">uEiy*u", tags=("V",), features=("1S", "IMPF")))
    audit.words("Form-I and form-IV first-person singular verbs across tense",
                find("Eu*o", ">uEiy*u", tags=("V",), features=("1S",)), 11)
    audit.words("Form-X singular imperative istaʿidh", find("{sotaEi*o", tags=("V",), features=("IMPV", "2MS")))
    audit.words("Refuge noun maʿādh", find("maEaA*", tags=("N",)))
    audit.words("All verbs under the ʿ-w-dh root", find(tags=("V",), root="Ew*"))
    audit.words("All annotations under the ʿ-w-dh root", find(root="Ew*"))


def prayers(audit, rows):
    audit.words("All feminine plural ṣalāh lemma tokens", rows, 5)
    contexts = {
        (2, 157): "divine blessings",
        (2, 238): "guarding the prayers",
        (9, 99): "the Messenger’s prayers or supplications",
        (22, 40): "places of worship in a list of buildings",
        (23, 9): "maintaining their prayers",
    }
    by_verse = {row.ref[:2]: row for row in rows}
    if contexts.keys() != by_verse.keys() or len(by_verse) != len(rows):
        raise ValueError("The source matches differ from the documented five contexts")
    for ref, context in contexts.items():
        audit.words(f"Plural ṣalāh in {ref[0]}:{ref[1]} referring to {context}", [by_verse[ref]])
    audit.words("Plural examples referring to keeping or maintaining one's prayers",
                (by_verse[ref] for ref in ((2, 238), (23, 9))))
    audit.words("Keeping prayers or the Messenger's prayers and supplications",
                (by_verse[ref] for ref in ((2, 238), (9, 99), (23, 9))))
    audit.words("Plural with an attached article", (row for row in rows if row.definite))
    audit.words("Plural with an attached possessive pronoun", (row for row in rows if row.possessive))


def numeral_pairs(sevens, skies):
    return [
        (seven, skies[seven.chapter, seven.verse, seven.word + step])
        for seven in sevens
        for step in (-1, 1)
        if (seven.chapter, seven.verse, seven.word + step) in skies
    ]


def heavens(audit, pairs, seven_words, skies):
    numerals_first = [(seven, sky) for seven, sky in pairs if seven.word < sky.word]
    nouns_first = [(seven, sky) for seven, sky in pairs if sky.word < seven.word]
    audit.words("All sabʿ lemma tokens", seven_words)
    audit.words("Sabʿ tokens tagged as nouns", (row for row in seven_words if row.tag == "N"))
    audit.words("All feminine plural samāʾ lemma tokens", skies.values())
    audit.measure("Adjacent sabʿ and feminine plural samāʾ in either order", len(pairs), 7)
    audit.words("Numeral-first construction with the noun following in genitive",
                (seven for seven, sky in numerals_first
                 if not seven.definite and "GEN" in sky.features and "INDEF" in sky.features))
    audit.words("Heavens-first construction with both definite words sharing case",
                (sky for seven, sky in nouns_first if seven.definite and sky.definite
                 and seven.features & sky.features & {"NOM", "ACC", "GEN"}))
    audit.words("Heavens noun positions in the adjacent constructions", (sky for _, sky in pairs))
    # These are examples of a separately attested expression, not an exhaustive semantic scan.
    audit.words("Numeral in illustrative related expressions at 23:17 and 78:12",
                (seven for seven in seven_words if seven.ref[:2] in {(23, 17), (78, 12)}))


def crosscheck(audit, qul, qalu, refuge_rows, prayer_rows, pairs):
    qul_spellings = {"قل", "وقل", "فقل"}
    qalu_spellings = {"قالوا", "وقالوا", "فقالوا", "لقالوا"}
    refuge_spellings = {"أعوذ", "وأعوذ"}
    prayer_spellings = {
        "صلوات", "الصلوات", "وصلوات", "صلواتهم",
        "صلوت", "الصلوت", "وصلوت", "صلوتهم",
    }
    seven_spellings = {"سبع", "السبع"}
    heavens_spellings = {"سموت", "سموات", "سماوات", "السموت", "السموات", "السماوات"}
    for edition in EDITIONS:
        candidates = defaultdict(list)
        verses = defaultdict(list)
        for c, v, w, raw in text_words(edition):
            spelling = letters(raw)
            row = c, v, w, raw
            verses[c, v].append((spelling, row))
            if spelling in qul_spellings:
                candidates["qul skeleton"].append(row)
                if re.search(r"ق[\u064B-\u0652]*ُ", raw):
                    candidates["qul with ḍamma on qāf"].append(row)
                else:
                    candidates["qul skeleton without ḍamma on qāf"].append(row)
            if spelling in qalu_spellings:
                candidates["qālū with or without attested prefixes"].append(row)
            if spelling in refuge_spellings:
                candidates["aʿūdhu with or without wa-"].append(row)
            if spelling in prayer_spellings:
                candidates["plural ṣalāh including attested clitics"].append(row)

        for sequence in verses.values():
            for (left, left_row), (right, right_row) in zip(sequence, sequence[1:]):
                if left in seven_spellings and right in heavens_spellings:
                    candidates["adjacent seven and heavens in either order"].append(right_row)
                if left in heavens_spellings and right in seven_spellings:
                    candidates["adjacent seven and heavens in either order"].append(left_row)

        for name, hits in candidates.items():
            add_text_matches(audit, f"{edition}, {name}", edition, hits)
        for name, rows in (
            ("qul with ḍamma on qāf", qul),
            ("qālū with or without attested prefixes", qalu),
            ("aʿūdhu with or without wa-", refuge_rows),
            ("plural ṣalāh including attested clitics", prayer_rows),
            ("adjacent seven and heavens in either order", [sky for _, sky in pairs]),
        ):
            verse_membership_differences(audit, f"{edition} vs Corpus, differing verses for {name}",
                                         candidates[name], [row.ref for row in rows])


def main():
    audit = Audit(__file__)
    qul = find("qaAla", tags=("V",), features=("IMPV", "2MS"))
    qalu = find("qaAla", tags=("V",), features=("PERF", "3MP"))
    refuge_rows = find("Eu*o", tags=("V",), features=("1S", "IMPF"))
    prayer_rows = find("Salaw`p", tags=("N",), features=("FP",))
    skies = {row.ref: row for row in find("samaA^'", tags=("N",), features=("FP",))}
    seven_words = find("saboE")
    pairs = numeral_pairs(seven_words, skies)
    cohorts = {
        "qul": {row.ref for row in qul},
        "qalu": {row.ref for row in qalu},
        "refuge root": {row.ref for row in find(root="Ew*")},
        "plural prayer noun": {row.ref for row in prayer_rows},
        "seven and heavens": {row.ref for pair in pairs for row in pair},
    }
    segmentation = segments_at(set.union(*cohorts.values()))
    speech(audit, qul, qalu, segmentation)
    refuge(audit, refuge_rows)
    prayers(audit, prayer_rows)
    heavens(audit, pairs, seven_words, skies)
    crosscheck(audit, qul, qalu, refuge_rows, prayer_rows, pairs)
    record_segments(audit.folder / "segments.tsv", cohorts, segmentation)
    audit.save()


if __name__ == "__main__":
    main()
