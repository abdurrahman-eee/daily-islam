"""Reproduce the published Al-Qadr word and letter counts."""

import csv
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, SOURCES, annotations, tokens
from readings import reading_inputs
from verse_pairs import BASMALA, reading_keys

FOLDER = Path(__file__).resolve().parent
CHAPTER = 97
PHRASE = ("ليلة", "القدر")
PRONOUN = {"هي", "هى"}


def list_values(values):
    return ", ".join(map(str, values))


def check_reading(audit, writer, source, rows):
    keys = reading_keys(rows, "letters")
    chapter = [row for row in rows if row.chapter == CHAPTER]
    words = [(row.native_verse, row.hafs_verses, position, word)
             for row in chapter for position, word in enumerate(keys[CHAPTER, row.native_verse], 1)]
    opening_words = tuple(tokens(chapter[0].text))
    has_header = opening_words[:len(BASMALA)] == BASMALA
    positions = [ordinal for ordinal, (*_, word) in enumerate(words, 1) if word in PRONOUN]

    phrase_hits = [(c, v, position, words[position - 1:position + 1])
                   for (c, v), words in keys.items() for position in range(1, len(words))
                   if words[position - 1:position + 1] == PHRASE]
    letters_by_hit = [sum(map(len, phrase)) for _, _, _, phrase in phrase_hits]
    counts = list_values(len(keys[CHAPTER, row.native_verse]) for row in chapter)
    audit.measure(f"{source}: written words by numbered verse", counts, "5, 5, 6, 9, 5")
    audit.measure(f"{source}: written words without heading", len(words), 30)
    audit.measure(f"{source}: position of the standalone pronoun", list_values(positions), "27")
    audit.measure(f"{source}: phrase positions in the whole Quran",
                  list_values(f"{c}:{v}:{position}" for c, v, position, _ in phrase_hits),
                  "97:1:4, 97:2:4, 97:3:1")
    audit.measure(f"{source}: letters in each occurrence of laylat al-qadr",
                  list_values(letters_by_hit), "9, 9, 9")
    audit.measure(f"{source}: letters across all three occurrences", sum(letters_by_hit), 27)
    audit.measure(f"{source}: words if the Basmala heading is counted", len(words) + len(BASMALA), 34)
    audit.measure(f"{source}: pronoun position if the Basmala heading is counted",
                  list_values(p + len(BASMALA) for p in positions), "31")

    for ordinal, (verse, hafs_verses, position, word) in enumerate(words, 1):
        writer.writerow((source, "yes" if has_header else "no", verse, list_values(hafs_verses),
                         position, ordinal, ordinal + len(BASMALA), word, len(word)))


def check_corpus(audit, writer):
    chapter = [entry for entry in annotations() if entry.chapter == CHAPTER]
    word_refs = list(dict.fromkeys(entry.ref for entry in chapter))
    ordinals = {ref: index for index, ref in enumerate(word_refs, 1)}
    pronoun_refs = {entry.ref for entry in chapter
                    if entry.form == "hiYa" and entry.tag == "PRON" and "3FS" in entry.features}
    starts = [(left.verse, left.word) for left, right in zip(chapter, chapter[1:])
              if left.verse == right.verse and right.word == left.word + 1
              and left.lemma == "layolap" and right.lemma == "qador" and right.definite]
    audit.measure("Corpus v0.4: distinct written-word positions in Al-Qadr", len(word_refs), 30)
    audit.measure("Corpus v0.4: 3FS pronoun hiya ordinal by written word",
                  list_values(ordinals[ref] for ref in sorted(pronoun_refs)), "27")
    audit.measure("Corpus v0.4: laylat al-qadr positions by lemma",
                  list_values(f"97:{v}:{w}" for v, w in starts), "97:1:4, 97:2:4, 97:3:1")

    morphology = SOURCES / "quranic-corpus-morphology-0.4.txt"
    segment_count = 0
    pronoun_segments = []
    with morphology.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.startswith("(97:"):
                continue
            location, form, tag, features = line.rstrip("\n").split("\t")
            c, v, w, segment = map(int, location[1:-1].split(":"))
            segment_count += 1
            writer.writerow((v, w, ordinals[c, v, w], segment, segment_count, form, tag, features))
            if (c, v, w) in pronoun_refs and tag == "PRON":
                pronoun_segments.append(segment_count)
    audit.measure("Corpus v0.4: word segments including separate prefixes and suffixes", segment_count, 45)
    audit.measure("Corpus v0.4: pronoun position when counting segments",
                  list_values(pronoun_segments), "41")


def main():
    audit = Audit(__file__)
    with (
        (FOLDER / "chapter-words.tsv").open("w", encoding="utf-8", newline="") as word_stream,
        (FOLDER / "corpus-segments.tsv").open("w", encoding="utf-8", newline="") as segment_stream,
    ):
        word_rows = csv.writer(word_stream, delimiter="\t", lineterminator="\n")
        segment_rows = csv.writer(segment_stream, delimiter="\t", lineterminator="\n")
        word_rows.writerow(("source", "embedded_basmala_removed", "native_verse", "hafs_verses",
                            "word_in_verse", "word_in_surah", "word_with_basmala", "base_word", "base_letters"))
        segment_rows.writerow(("verse", "word_in_verse", "word_in_surah", "segment_in_word",
                               "segment_in_surah", "buckwalter", "tag", "features"))
        for source, rows in reading_inputs():
            check_reading(audit, word_rows, source, rows)
        check_corpus(audit, segment_rows)
    audit.save()


if __name__ == "__main__":
    main()
