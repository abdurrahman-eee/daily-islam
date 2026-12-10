"""Compare calendar word counts across Corpus features and Arabic orthographies."""

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, SOURCES, find, require, scripture, tokens, verse_body


DAY = "yawom"
THAT_DAY = "yawoma}i*"
MONTH = "$ahor"
NUMBERS = {"M": "singular", "MD": "dual", "MP": "plural", "FP": "plural"}
CASES = {"NOM", "ACC", "GEN"}

# Work with full written words, allowing a conjunction, preposition and article.
# ل + ال is written لل. The Uthmani plural at 14:5 has an additional spelling.
PREFIX = r"(?:[وف])?(?:(?:[بكل])?(?:ال)?|لل)"
FORMS = {
    "day singular without pronoun": r"يوما?",
    "day singular with pronoun": r"يوم(?:كم|هم)",
    "day dual": r"يوم(?:ان|ين)",
    "day plural": r"[أا]ي[اى]ما?",
    "that-day compound": r"يومئذ",
    "month singular": r"شهرا?",
    "month dual": r"شهر(?:ان|ين)",
    "month plural": r"(?:[أا]شهر|شهور)",
}


def single_feature(row, allowed):
    matches = row.features.intersection(allowed)
    require(len(matches) == 1, f"Expected one of {set(allowed)} at {row.ref}: {matches}")
    return next(iter(matches))


def category(row):
    if row.lemma == THAT_DAY:
        return "that-day compound"
    number = NUMBERS[single_feature(row, NUMBERS)]
    if row.lemma == MONTH:
        return f"month {number}"
    if number != "singular":
        return f"day {number}"
    return "day singular with pronoun" if row.possessive else "day singular without pronoun"


def selected_segments(positions):
    """Keep the visible stem and annotation of each affix at selected positions."""
    selected = defaultdict(list)
    path = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with path.open(encoding="utf-8") as source:
        for line in source:
            if not line.startswith("("):
                continue
            location, spelling, tag, features = line.rstrip().split("\t")
            c, v, w, _ = map(int, location[1:-1].split(":"))
            ref = (c, v, w)
            if ref in positions:
                selected[ref].append((spelling, tag, features.split("|")))
    return selected


def read_spelling(edition):
    patterns = [(label, re.compile(PREFIX + stem)) for label, stem in FORMS.items()]
    matches = defaultdict(list)
    for chapter, verses in scripture(edition).items():
        for verse in verses:
            words = tokens(verse_body(edition, chapter, verse))
            for position, word in enumerate(words, 1):
                for label, pattern in patterns:
                    if pattern.fullmatch(word):
                        matches[label, chapter, verse].append((position, word))
    return matches


def count_by_verse(corpus_groups, label):
    return Counter((row.chapter, row.verse) for row in corpus_groups[label])


def audit_spelling(audit, corpus_groups, editions):
    for edition, matches in editions.items():
        for label in FORMS:
            observed = {(c, v): words for (name, c, v), words in matches.items() if name == label}
            spell_counts = Counter({ref: len(words) for ref, words in observed.items()})
            corpus_counts = count_by_verse(corpus_groups, label)
            rule = f"{edition} complete spelling: {label}"
            for (c, v), words in observed.items():
                audit.hits.extend((rule, edition, c, v, position, word, "") for position, word in words)
            audit.measure(rule, sum(spell_counts.values()), sum(corpus_counts.values()))
            differences = [
                f"{c}:{v} ({corpus_counts[c, v]} vs {spell_counts[c, v]})"
                for c, v in sorted(corpus_counts.keys() | spell_counts.keys())
                if corpus_counts[c, v] != spell_counts[c, v]
            ]
            audit.measure(f"{rule}, disagreements by verse", len(differences), 0)
            if differences:
                audit.measure(f"{rule}, Corpus vs spelling disagreement locations", ", ".join(differences))


def audit_calendar_readings(audit, groups):
    singular = groups["day singular without pronoun"]
    possessive = groups["day singular with pronoun"]
    all_singular = singular + possessive
    compound = groups["that-day compound"]
    dual = groups["day dual"]
    plurals = groups["day plural"]
    day_lemma = all_singular + dual + plurals
    month_singular = groups["month singular"]
    month_all = month_singular + groups["month dual"] + groups["month plural"]

    audit.words("Day singular, no possessive suffix", singular, 365)
    audit.words("Day singular with possessive suffixes included", all_singular, 365)
    audit.words("Day singular, nouns only and no possessive suffix", (r for r in singular if r.tag == "N"), 365)
    audit.words("Day singular, Corpus time-adverb tag", (r for r in singular if r.tag == "T"))
    audit.words("Day singular, Corpus definite article", (r for r in singular if r.definite))
    audit.words("Day singular, neither definite article nor pronoun", (r for r in singular if not r.definite))
    audit.measure("Verses with at least one unpossessed singular day token",
                  len({(r.chapter, r.verse) for r in singular}))
    audit.words("Full yawm lemma, all number forms", day_lemma)
    audit.words("Yawm lemma plus the separate yawma'idh lemma", day_lemma + compound)
    audit.words("Y-W-M root, as annotated by the Corpus", find(root="ywm"))
    audit.words("Plural day tokens, all plural tags", plurals, 30)
    audit.words("Plural and dual day tokens", plurals + dual, 30)
    audit.words("Plural and dual day tokens under the 29-day comparison", plurals + dual, 29)
    audit.words("Day dual plus Corpus masculine-plural feature only",
                dual + [r for r in plurals if "MP" in r.features], 29)
    audit.words("Plural and dual day tokens, Corpus noun tag only",
                (r for r in plurals + dual if r.tag == "N"), 29)
    audit.words("Shahr singular, all cases and article choices", month_singular, 12)
    audit.words("Shahr singular, with definite article", (r for r in month_singular if r.definite), 12)
    audit.words("Shahr lemma including dual and plural", month_all, 12)
    audit.measure("Distinct verses with singular shahr", len({(r.chapter, r.verse) for r in month_singular}))
    audit.measure("Distinct verses with any shahr form", len({(r.chapter, r.verse) for r in month_all}))

    # This parallel expresses the published spelling exclusion using morphology:
    # article-bearing forms and the exact bare accusative-tanwīn form are removed.
    short = [r for r in singular if not r.definite and r.form != "yawomFA"]
    audit.words("354 recipe: unpossessed singular day after article and bare yawman exclusions", short, 274)
    audit.words("354 recipe: separately annotated compound included", compound, 70)
    audit.words("354 recipe: both observed possessive suffix types restored", possessive, 10)
    audit.words("354 recipe: three groups combined", short + compound + possessive, 354)

    for lemma, phrase in (("diyn", "yawm al-dīn"), ("qiya`map", "yawm al-qiyāmah")):
        positions = {r.ref for r in find(lemma, definite=True, features=("GEN",))}
        hits = [r for r in singular if (r.chapter, r.verse, r.word + 1) in positions]
        audit.words(f"Unpossessed singular in the definite genitive phrase {phrase}", hits)
    audit.words("Unpossessed singular in duration-comparison verses 22:47, 32:5, 70:4",
                (r for r in singular if r.ref[:2] in {(22, 47), (32, 5), (70, 4)}))


def audit_spelling_shortcuts(audit, editions):
    for edition, matches in editions.items():
        lines = [(c, v, word) for c, verses in scripture(edition).items() for v in verses
                 for word in tokens(verse_body(edition, c, v))]
        for needle in ("يوم", "أيام", "شهر"):
            audit.measure(f"{edition} raw substring {needle}, all matches",
                          sum(needle in word for _, _, word in lines))
        examples = [(c, v) for c, v, word in lines if word == "القيوم"]
        audit.measure(f"{edition} al-qayyūm substring false positives for yawm",
                      len(examples))
        covered = sum(len(words) for (label, _, _), words in matches.items() if label.startswith("day"))
        audit.measure(f"{edition} total classified yawm spellings, excluding the compound",
                      covered)


def record_grammar(output, rows, segments, editions):
    """Record feature combinations with Arabic spelling evidence at each hit."""
    matched_within_verse = Counter()
    distribution = Counter()
    with (output / "grammar.tsv").open("w", newline="", encoding="utf-8") as target:
        writer = csv.writer(target, delimiter="\t", lineterminator="\n")
        writer.writerow(("chapter", "verse", "corpus_word", "category", "pos", "case",
                         "corpus_number", "definite_article", "prefixes", "suffixes",
                         "uthmani_base_spelling", "simple_plain_base_spelling", "corpus_form"))
        for row in rows:
            label = category(row)
            pos = label, row.chapter, row.verse
            within = matched_within_verse[pos]
            matched_within_verse[pos] += 1
            prefixes = " + ".join(f"{spelling}:{tag}" for spelling, tag, features in segments[row.ref]
                                  if features[0] == "PREFIX")
            suffixes = " + ".join(f"{spelling}:{tag}" for spelling, tag, features in segments[row.ref]
                                  if features[0] == "SUFFIX")
            case = single_feature(row, CASES) if row.lemma != THAT_DAY else ""
            number = single_feature(row, NUMBERS) if row.lemma != THAT_DAY else ""
            comparison = []
            for matches in editions.values():
                edition_matches = matches.get(pos, [])
                comparison.append(edition_matches[within][1] if within < len(edition_matches) else "")
            writer.writerow((*row.ref, label, row.tag, case, number, row.definite, prefixes,
                             suffixes, *comparison, row.form))
            distribution[label, row.tag, case, number, row.definite, bool(prefixes), bool(suffixes)] += 1

    with (output / "grammar-breakdown.tsv").open("w", newline="", encoding="utf-8") as target:
        writer = csv.writer(target, delimiter="\t", lineterminator="\n")
        writer.writerow(("category", "pos", "case", "corpus_number", "definite_article",
                         "attached_prefix", "attached_suffix", "tokens"))
        writer.writerows((*features, count) for features, count in sorted(distribution.items()))


def main():
    audit = Audit(__file__)
    rows = find(DAY, THAT_DAY, MONTH)
    positions = {row.ref for row in rows}
    require(len(positions) == len(rows), "Multiple selected lemmas at a single position")
    groups = defaultdict(list)
    for row in rows:
        groups[category(row)].append(row)
    editions = {edition: read_spelling(edition) for edition in EDITIONS}
    segments = selected_segments(positions)
    audit_calendar_readings(audit, groups)
    audit_spelling(audit, groups, editions)
    audit_spelling_shortcuts(audit, editions)
    record_grammar(audit.folder, rows, segments, editions)
    audit.save()


if __name__ == "__main__":
    main()
