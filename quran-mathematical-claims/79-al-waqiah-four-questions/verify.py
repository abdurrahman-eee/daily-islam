"""Find the ordered 'have you considered / you or We' question pairs."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, SOURCES, annotations
from readings import reading_inputs
from verse_pairs import reading_keys

FOLDER = Path(__file__).resolve().parent
ALIF_FOR_ANCHORS = str.maketrans("أإآء", "اااا")
QUESTION = "أفرأيتم"
YOU = "أأنتم"
US = "أم نحن"
PROMPTS = (58, 63, 68, 71)
CHALLENGES = (59, 64, 69, 72)
EXPECTED_FORMS = {
    QUESTION: "26:75:2, 39:38:10, 53:19:1, 56:58:1, 56:63:1, 56:68:1, 56:71:1",
    YOU: "2:140:14, 25:17:9, 56:59:1, 56:64:1, 56:69:1, 56:72:1, 79:27:1",
    US: "56:59:3, 56:64:3, 56:69:5, 56:72:4",
}


def joined(items):
    return ", ".join(map(str, items))


def ref(chapter, verses, position):
    return f"{chapter}:{'+'.join(map(str, verses))}:{position}"


def written_occurrences(verses):
    hits = defaultdict(list)
    for (chapter, verse), words in verses.items():
        for index, word in enumerate(words, 1):
            anchor = word.translate(ALIF_FOR_ANCHORS)
            if anchor in {"افرايتم", "افريتم"}:
                hits[QUESTION].append((chapter, verse, index, word))
            if anchor == "اانتم":
                hits[YOU].append((chapter, verse, index, word))
            if anchor == "ام" and words[index:index + 1] == ("نحن",):
                hits[US].append((chapter, verse, index, f"{word} نحن"))
    return hits


def check_written(audit, writer, source, rows):
    verses = reading_keys(rows, "letters")
    marked = reading_keys(rows, "written")
    hafs = {(row.chapter, row.native_verse): row.hafs_verses for row in rows}
    hits = written_occurrences(verses)
    for anchor, expected in EXPECTED_FORMS.items():
        locations = []
        for chapter, verse, word, base in hits[anchor]:
            mapped = ref(chapter, hafs[chapter, verse], word)
            words = marked[chapter, verse]
            width = 2 if anchor == US else 1
            writer.writerow((source, anchor, ref(chapter, (verse,), word), mapped,
                             base, " ".join(words[word - 1:word - 1 + width])))
            locations.append(mapped)
        if source == "Warsh" and anchor == YOU:
            expected = expected.removeprefix("2:140:14, ")
        audit.measure(f"{source}: all written {anchor} anchor locations in Ḥafṣ coordinates",
                      joined(locations), expected)
    prompt_refs = {(c, v) for c, v, pos, _ in hits[QUESTION] if pos == 1}
    you_refs = {(c, v) for c, v, pos, _ in hits[YOU] if pos == 1}
    us_refs = {(c, v) for c, v, _, _ in hits[US]}
    pairs = [(c, v, v + 1) for c, v in sorted(prompt_refs) if (c, v + 1) in you_refs & us_refs]
    audit.measure(f"{source}: ordered question pairs in Ḥafṣ coordinates",
                  joined(f"{c}:{hafs[c, a][0]}–{hafs[c, b][0]}" for c, a, b in pairs),
                  joined(f"56:{a}–{b}" for a, b in zip(PROMPTS, CHALLENGES, strict=True)))
    across_verse = [(c, v) for (c, v), words in verses.items()
                    if words[-1].translate(ALIF_FOR_ANCHORS) == "ام"
                    and verses.get((c, v + 1), ())[:1] == ("نحن",)]
    audit.measure(f"{source}: additional {US} pairs crossing a verse boundary", len(across_verse), 0)


def word_prefixes():
    prefixes = defaultdict(set)
    source = SOURCES / "quranic-corpus-morphology-0.4.txt"
    with source.open(encoding="utf-8") as lines:
        for line in lines:
            if line.startswith("("):
                location, _, tag, features = line.rstrip("\n").split("\t")
                if "PREFIX" in features.split("|"):
                    word = tuple(map(int, location[1:-1].split(":")[:3]))
                    prefixes[word].add(tag)
    return prefixes


def check_grammar(audit, writer):
    entries = annotations()
    prefixes = word_prefixes()
    verses = defaultdict(list)
    for entry in entries:
        verses[entry.chapter, entry.verse].append(entry)

    prompt_refs = {(e.chapter, e.verse) for e in entries if e.word == 1 and e.tag == "V"
                   and e.lemma == "ra'aA" and {"2MP", "PERF"} <= e.features
                   and {"INTG", "SUP"} <= prefixes[e.ref]}
    interrogative_you = [e for e in entries if e.word == 1 and e.tag == "PRON"
                         and "2MP" in e.features and "INTG" in prefixes[e.ref]]
    direct_you = [e for e in interrogative_you if prefixes[e.ref] == {"INTG"}]
    you_refs = {(e.chapter, e.verse) for e in direct_you}
    us_locations = []
    frames = []
    for (chapter, verse), words in verses.items():
        for either, us in zip(words, words[1:]):
            if either.lemma != ">am" or either.tag != "CONJ" or us.form != "naHonu" or us.tag != "PRON":
                continue
            if us.word != either.word + 1 or "1P" not in us.features:
                continue
            us_locations.append(ref(chapter, (verse,), either.word))
            if (chapter, verse) not in you_refs or (chapter, verse - 1) not in prompt_refs:
                continue
            for verb in words:
                if not (1 < verb.word < either.word and verb.tag == "V"
                        and "2MP" in verb.features and {"PERF", "IMPF"} & verb.features and verb.root):
                    continue
                for noun in words:
                    if (noun.word == us.word + 1 and noun.word == words[-1].word and noun.tag == "N"
                            and {"ACT", "PCPL", "MP", "NOM"} <= noun.features and noun.root == verb.root):
                        frames.append((verb, noun))
    audit.measure("Corpus v0.4: verse-initial interrogative of seeing",
                  joined(f"{c}:{v}" for c, v in sorted(prompt_refs)), "53:19, 56:58, 56:63, 56:68, 56:71")
    audit.measure("Corpus v0.4: verse-initial interrogative word with a second-person plural pronoun",
                  joined(f"{e.chapter}:{e.verse}" for e in interrogative_you),
                  "53:21, 56:59, 56:64, 56:69, 56:72, 79:27")
    audit.measure("Corpus v0.4: verse-initial second-person plural pronoun with only the question prefix",
                  joined(f"{c}:{v}" for c, v in sorted(you_refs)), "56:59, 56:64, 56:69, 56:72, 79:27")
    audit.measure("Corpus v0.4: all 'or We' conjunction-pronoun positions",
                  joined(us_locations), EXPECTED_FORMS[US])
    audit.measure("Corpus v0.4: complete adjacent-verse frames with a shared root",
                  joined(f"{verb.chapter}:{verb.verse}" for verb, _ in frames),
                  joined(f"56:{verse}" for verse in CHALLENGES))
    audit.measure("Corpus v0.4: roots of the finite verb and matching participle",
                  joined(verb.root for verb, _ in frames), "xlq, zrE, nzl, n$A")
    tense = joined("IMPF" if "IMPF" in verb.features else "PERF" for verb, _ in frames)
    audit.measure("Corpus v0.4: finite verb aspect in textual order", tense, "IMPF, IMPF, PERF, PERF")
    form_iv = [verb.verse for verb, noun in frames if "(IV)" in verb.features and "(IV)" in noun.features]
    audit.measure("Corpus v0.4: verses with Form IV on both sides", joined(form_iv), "69, 72")
    for verb, noun in frames:
        writer.writerow((verb.chapter, verb.verse, verb.word, verb.form, "+".join(sorted(verb.features)),
                         noun.word, noun.form, "+".join(sorted(noun.features)), verb.root))


def main():
    audit = Audit(__file__)
    with (
        (FOLDER / "surface-occurrences.tsv").open("w", encoding="utf-8", newline="") as surface_stream,
        (FOLDER / "grammar-frames.tsv").open("w", encoding="utf-8", newline="") as grammar_stream,
    ):
        surface = csv.writer(surface_stream, delimiter="\t", lineterminator="\n")
        grammar = csv.writer(grammar_stream, delimiter="\t", lineterminator="\n")
        surface.writerow(("source", "anchor", "native_position", "hafs_position", "base_form", "marked_form"))
        grammar.writerow(("chapter", "verse", "verb_word", "verb_form", "verb_features",
                          "participle_word", "participle_form", "participle_features", "shared_root"))
        for source, rows in reading_inputs():
            check_written(audit, surface, source, rows)
        check_grammar(audit, grammar)
    audit.save()


if __name__ == "__main__":
    main()
