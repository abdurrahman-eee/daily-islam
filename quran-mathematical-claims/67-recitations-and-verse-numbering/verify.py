"""Compare native numbering and selected grammatical forms across sourced readings."""

import csv
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, letters, require, scripture, tokens, verse_body

FOLDER = Path(__file__).resolve().parent
SOURCES = FOLDER / "sources"
WITNESSES = (
    ("qpc-hafs", "QPC Ḥafṣ", 6236),
    ("hafs-nastaliq", "Ḥafṣ Nastaliq transcription", 6236),
    ("warsh", "Warsh", 6214),
    ("qalun", "Qālūn", 6214),
    ("shubah", "Shuʿbah", 6236),
    ("duri", "Al-Dūrī from Abū ʿAmr", 6218),
    ("susi", "Al-Sūsī", 6217),
)


def read_rows(key, count, meta, reference):
    path = SOURCES / f"{key}.json"
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == meta["sha256"] and len(data) == meta["bytes"],
            f"Snapshot identity differs for {key}")
    chapters = json.loads(data)
    require(set(map(int, chapters)) == set(reference), f"Unexpected chapter IDs for {key}")
    rows = []
    for c in sorted(reference):
        for v, row in enumerate(chapters[str(c)], 1):
            require(row["chapter"] == c and row["verse"] == v, f"Unexpected native coordinate for {key}")
            mapping = row["number_in_hafs"]
            require(isinstance(mapping, list) and bool(mapping)
                    and set(mapping) <= set(reference[c]), f"Invalid supplied cross-reference for {key} {c}:{v}")
            rows.append((c, v, mapping, row["text"]))
    require(len(rows) == count, f"Unexpected native row count for {key}")
    return rows


def tally(audit, label, rows):
    sizes = Counter(chapter for chapter, _, _, _ in rows)
    sums = [chapter + size for chapter, size in sizes.items()]
    even = [value for value in sums if value % 2 == 0]
    audit.measure(f"{label}: native numbered verses versus the Ḥafṣ comparison", len(rows), 6236)
    audit.measure(f"{label}: even chapter number plus native verse count", len(even), 57)
    audit.measure(f"{label}: odd chapter number plus native verse count", len(sums) - len(even), 57)
    audit.measure(f"{label}: even-group sum equals this witness's native verse total",
                  sum(even) == len(rows), True)
    audit.measure(f"{label}: first native verse of chapter 1 starts with the written Basmala",
                  letters(rows[0][3], unify_alif=True).startswith("بسم"))
    for c, v in ((54, 1), (57, 25)):
        hits = [(i, native, mapping) for i, (chapter, native, mapping, _) in enumerate(rows, 1)
                if chapter == c and v in mapping]
        require(bool(hits), f"No supplied mapping for {label} and {c}:{v}")
        audit.measure(f"{label}: mapped native verses for Ḥafṣ {c}:{v}",
                      ", ".join(f"{c}:{native} (maps to {','.join(map(str, mapping))})" for _, native, mapping in hits))
        if (c, v) == (54, 1):
            audit.measure(f"{label}: verses after the last mapped native verse for Ḥafṣ 54:1",
                          len(rows) - hits[-1][0], 1389)
        else:
            audit.measure(f"{label}: ordinal of first mapped native verse for Ḥafṣ 57:25", hits[0][0], 5100)


def form_in(text, ref):
    words = tokens(text, mode="written")
    if ref == (1, 4) or ref == (3, 133):
        return words[0]
    if ref == (2, 10):
        return words[-1]
    return next(word for word in words if letters(word, unify_alif=True) == "واتخذوا")


def grammatical_observation(form, ref):
    decomposed = unicodedata.normalize("NFD", form)
    if ref == (1, 4):
        # The long alif is a separate sign in these digital editions.
        return "mālik (long vowel)" if ("ٰ" in form or "ا" in form) else "malik (short vowel)"
    if ref == (2, 10):
        return "yukadhdhibūna (doubled dhāl)" if re.search("ذ[\u064b-\u065f]*ّ", decomposed) else "yakdhibūna (undoubled dhāl)"
    if ref == (2, 125):
        mark = re.search(r"خ([َِ])", decomposed)
        require(mark is not None, f"No fatha or kasra on khāʾ in {form!r}")
        return "ittakhadhū (third-person plural perfect)" if mark[1] == "َ" else "ittakhidhū (second-person plural imperative)"
    return "attached wa-" if letters(form).startswith("و") else "no attached wa-"


def main():
    metadata = {Path(row["path"]).stem: row for row in json.loads((SOURCES / "upstream-sources.json").read_bytes())
                if row.get("path", "").startswith("data/quranpedia/")}
    hafs_verses = scripture("Uthmani")
    baseline = [(c, v, [v], verse_body("Uthmani", c, v)) for c, verses in hafs_verses.items() for v in verses]
    audit = Audit(__file__)
    with (FOLDER / "reading-evidence.tsv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, delimiter="\t", lineterminator="\n")
        writer.writerow(("witness", "Hafs chapter", "Hafs verse", "native verse", "form", "observation"))
        datasets = [("Tanzil Uthmani Ḥafṣ", baseline)]
        datasets.extend((label, read_rows(key, count, metadata[key], hafs_verses))
                        for key, label, count in WITNESSES)
        for label, rows in datasets:
            tally(audit, label, rows)
            for ref in ((1, 4), (2, 10), (2, 125), (3, 133)):
                c, v = ref
                hits = [(native, text) for chapter, native, mapping, text in rows
                        if chapter == c and v in mapping]
                require(len(hits) == 1, f"Expected one mapped passage for {label} {c}:{v}")
                native, text = hits[0]
                word = form_in(text, ref)
                observation = grammatical_observation(word, ref)
                writer.writerow((label, c, v, native, word, observation))
                audit.measure(f"{label}: aligned form at Ḥafṣ {c}:{v}", observation)
    audit.save()


if __name__ == "__main__":
    main()
