"""Find reciprocal clause pairs by grammar and independently by written word order."""

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Annotation, Audit, SOURCES, annotations, letters, require
from readings import reading_inputs

FOLDER = Path(__file__).resolve().parent
NOMINAL_TAGS = {"N", "PN", "ADJ"}
CASE_TAGS = {"ACC", "GEN", "NOM"}
YA_VARIANTS = str.maketrans({"ى": "ي", "ے": "ي", "ی": "ي"})


@dataclass(frozen=True)
class Clause:
    head: Annotation
    object: Annotation
    preposition: Annotation
    complement: Annotation

    @property
    def acc_gen(self):
        return (self.head.tag == "V" and self.object.tag == self.complement.tag == "N"
                and "ACC" in self.object.features and "GEN" in self.complement.features)


def conjunction_positions():
    result = set()
    path = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.startswith("(") and "w:CONJ+" in line:
                location, _, tag, features = line.rstrip("\n").split("\t")
                if tag == "CONJ" and "w:CONJ+" in features.split("|"):
                    result.add(tuple(map(int, location[1:-1].split(":")[:3])))
    return result


def eligible_clauses(words):
    """Find four consecutive word slots with the required open parts of speech."""
    for start in range(1, len(words) - 2):
        heads = [row for row in words[start] if row.lemma
                 and (row.tag == "V" or {"ACT", "PCPL"} <= row.features)]
        objects = [row for row in words[start + 1] if row.lemma and row.tag in NOMINAL_TAGS]
        preps = [row for row in words[start + 2] if row.lemma and row.tag == "P"]
        complements = [row for row in words[start + 3] if row.lemma and row.tag in NOMINAL_TAGS]
        if heads and objects and preps and complements:
            yield start, tuple(Clause(*found) for found in product(heads, objects, preps, complements))


def swapped(first, second):
    a, b = first.object.lemma, first.complement.lemma
    return a != b and a == second.complement.lemma and b == second.object.lemma


def grammar_scan():
    documents = defaultdict(lambda: defaultdict(list))
    for row in annotations():
        documents[row.ref[:2]][row.word].append(row)
    conjunctions = conjunction_positions()
    windows = 0
    grammar_only = set()
    same_head_and_prep = set()
    strict = {}
    relaxed = {}
    separated = set()
    for (chapter, verse), words in documents.items():
        require(set(words) == set(range(1, len(words) + 1)), f"Nonsequential words in {chapter}:{verse}")
        windows += max(0, len(words) - 7)
        candidates = dict(eligible_clauses(words))
        for start, first_clauses in candidates.items():
            for following, second_clauses in candidates.items():
                if following < start + 4:
                    continue
                adjacent = following == start + 4
                for first, second in product(first_clauses, second_clauses):
                    if second.head.ref not in conjunctions:
                        continue
                    coord = (chapter, verse, start)
                    both_acc_gen = first.acc_gen and second.acc_gen
                    if adjacent and both_acc_gen:
                        grammar_only.add(coord)
                    if first.preposition.lemma != second.preposition.lemma:
                        continue
                    exact_heads = both_acc_gen and first.head.lemma == second.head.lemma
                    if adjacent and exact_heads:
                        same_head_and_prep.add(coord)
                    if not swapped(first, second):
                        continue
                    if exact_heads:
                        separated.add((chapter, verse, start, following))
                        if adjacent:
                            strict[coord] = first, second
                    if adjacent and first.head.root and first.head.root == second.head.root:
                        relaxed[coord] = first, second
    return windows, grammar_only, same_head_and_prep, strict, relaxed, separated


def consecutive_starts(positions):
    refs = set(positions)
    return sorted((c, v, w) for c, v, w in refs if (c, v, w + 8) in refs)


def refs_string(refs):
    return ", ".join(":".join(map(str, ref)) for ref in sorted(refs))


def spelling(text):
    return letters(text, unify_alif=True).translate(YA_VARIANTS)


def written_tokens(verse):
    words = [(word, key) for word in verse.text.split() if (key := spelling(word))]
    if verse.chapter != 1 and verse.native_verse == 1:
        if tuple(key for _, key in words[:4]) == ("بسم", "الله", "الرحمن", "الرحيم"):
            return words[4:]
    return words


def case_trace(block):
    case_marks = str.maketrans({"َ": "A", "ً": "A", "ِ": "G", "ٍ": "G", "ُ": "N", "ٌ": "N"})
    cases = []
    for index in (1, 3, 5, 7):
        text = block[index][0]
        final_letter = max(i for i, char in enumerate(text) if letters(char))
        ending = text[final_letter + 1:].translate(case_marks)
        cases.append(next((char for char in ending if char in "AGN"), "?"))
    return "".join(cases)


def spelling_scan(verses):
    """Open vocabulary scan. Matching middle words need no lookup dictionary."""
    windows = 0
    matches = {}
    without_conjunction_filter = set()
    for verse in verses:
        words = written_tokens(verse)
        windows += max(0, len(words) - 7)
        for index in range(len(words) - 7):
            block = words[index:index + 8]
            head, x, prep, y, other, y2, prep2, x2 = (key for _, key in block)
            if x != y and x == x2 and y == y2 and prep == prep2:
                first_head_spellings = {head, head.removeprefix("و")}
                if first_head_spellings & {other, other.removeprefix("و")}:
                    ref = (verse.chapter, verse.native_verse, index + 1)
                    without_conjunction_filter.add(ref)
                    if other.startswith("و") and other[1:] in first_head_spellings:
                        matches[ref] = verse.hafs_verses, " ".join(word for word, _ in block), case_trace(block)
    return windows, matches, without_conjunction_filter


def write_corpus(audit, strict, relaxed):
    with (FOLDER / "corpus-frames.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("chapter", "verse", "start_word", "end_word", "qualifies",
                         "first_verb", "second_predicate", "first_noun", "second_noun",
                         "preposition", "cases_in_noun_order"))
        for (c, v, start), (left, right) in sorted((relaxed | strict).items()):
            ref = (c, v, start)
            label = "strict finite verbs" if ref in strict else "same-root expansion"
            nouns = (left.object, left.complement, right.object, right.complement)
            cases = "/".join(",".join(sorted(r.features & CASE_TAGS)) or "unmarked" for r in nouns)
            writer.writerow((c, v, start, start + 7, label, left.head.lemma, right.head.lemma,
                             left.object.lemma, left.complement.lemma, left.preposition.lemma, cases))
            for clause in (left, right):
                for word in (clause.head, clause.object, clause.preposition, clause.complement):
                    audit.hits.append((f"{c}:{v}:{start} {label}", "Corpus v0.4",
                                       *word.ref, word.form, word.lemma))


def main():
    audit = Audit(__file__)
    windows, grammar_only, eligible, strict, relaxed, separated = grammar_scan()
    audit.measure("Within-verse eight-word Corpus windows examined", windows)
    audit.measure("Adjacent ACC/GEN clause pairs joined by wāw, before comparing lemmas", len(grammar_only))
    audit.measure("Pairs with the same verb and preposition, before requiring the nouns to swap", len(eligible))
    audit.measure("Shape-only positions with a different verb or preposition", refs_string(grammar_only - eligible))
    audit.measure("Eligible same-verb and same-preposition pairs without the swap", len(eligible - strict.keys()), 0)
    audit.measure("Strict reciprocal frames", len(strict), 9)
    audit.measure("Distinct verses with at least one strict frame", len({ref[:2] for ref in strict}), 8)
    audit.measure("Strict frames allowing further intervening words in the same verse", len(separated))
    audit.measure("Strict consecutive double frames, starting chapter:verse:word", refs_string(consecutive_starts(strict)), "3:27:1")
    audit.measure("Same-root frames also accepting an active participle predicate", len(relaxed), 10)
    audit.measure("Additional location after same-root expansion", refs_string(relaxed.keys() - strict.keys()), "6:95:6")
    audit.measure("Consecutive double frames after same-root expansion",
                  refs_string(consecutive_starts(relaxed)), "3:27:1")

    families = Counter(frozenset((left.object.lemma, left.complement.lemma)) for left, _ in strict.values())
    audit.measure("Night and day frames", families[frozenset(("layol", "nahaAr"))], 6)
    audit.measure("Living and dead frames", families[frozenset(("Hay~", "m~ay~it"))], 3)
    established_pairs = {frozenset(("layol", "nahaAr")), frozenset(("Hay~", "m~ay~it"))}
    audit.measure("Other noun pair families under the strict rule", len(set(families) - established_pairs), 0)
    write_corpus(audit, strict, relaxed)

    with (FOLDER / "written-frames.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("source", "chapter", "native_verse", "hafs_verse_mapping", "start_word", "words", "noun_case_vowels"))
        for label, verses in reading_inputs():
            searched, matches, optional = spelling_scan(verses)
            aligned = {(c, hafs, w) for (c, _, w), (mapping, _, _) in matches.items() for hafs in mapping}
            audit.measure(f"{label}: eight-word windows examined", searched)
            audit.measure(f"{label}: open spelling matches", len(matches), 9)
            audit.measure(f"{label}: new positions if attached wāw is optional", len(optional - matches.keys()), 0)
            audit.measure(f"{label}: unmatched coordinates versus the Corpus rule",
                          len(aligned ^ strict.keys()), 0)
            audit.measure(f"{label}: native consecutive double starts",
                          refs_string(consecutive_starts(matches)), "3:27:1")
            audit.measure(f"{label}: written noun case vowels agree with ACC/GEN/ACC/GEN",
                          sum(trace == "AGAG" for _, _, trace in matches.values()), 9)
            for (c, v, w), (mapping, arabic, trace) in sorted(matches.items()):
                writer.writerow((label, c, v, ",".join(map(str, mapping)), w, arabic, trace))
    audit.save()


if __name__ == "__main__":
    main()
