"""Rebuild the compact layout tables from the pinned public Dart files."""

import csv
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import letters, ordinals, require
from readings import checked_bytes

FOLDER = Path(__file__).resolve().parent / "sources"
LAYOUTS = (
    ("IndoPak 16-line", 548, "sixteen_line_indopak_layout.dart",
     "e0be3dee87b48e1a11b2d594415205fb188eca6b7da9613b3839cb08d0283fd9"),
    ("IndoPak 15-line", 610, "fifteen_line_indopak_layout.dart",
     "dbeb224b97aa88fafd7a2ca403b95ba22a88cb764245768a8cff1364757443d6"),
    ("IndoPak 13-line", 847, "thirteen_line_indopak_layout.dart",
     "07dc0f8c7b4e4bf1f7c80f5e5393113f42ff229e21e2f708068111f08a74b13f"),
)


def extract(directory):
    text = checked_bytes(directory / "text_indopak.dart",
                         "3ced376e8b477f3004aa9ceefe6ef4c56aa5e8fb7f4d0a338af94462b6f9ce0d").decode("utf-8")
    refs = list(ordinals("Uthmani"))
    raw_verses = [line.split("\u200c") for line in re.findall(r'^\s*"([^"]*)",?\s*$', text, re.M)]
    require(len(raw_verses) == len(refs), "IndoPak verse coverage differs")
    words = [[base for token in verse if (base := letters(token))] for verse in raw_verses]
    require(words[refs.index((18, 19))][33] == "وليتلطف", "Unexpected 18:19 alignment")
    FOLDER.mkdir(exist_ok=True)
    with (FOLDER / "indopak-verse-word-counts.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("chapter", "verse", "written_words"))
        writer.writerows((*ref, len(verse)) for ref, verse in zip(refs, words, strict=True))

    with (FOLDER / "indopak-page-starts.tsv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(("layout", "data_page", "chapter", "verse", "word_in_verse"))
        for layout, pages, filename, digest in LAYOUTS:
            text = checked_bytes(directory / filename, digest).decode("utf-8")
            records = re.findall(r"Page\s*\(\s*(\d+)\s*,\s*\[(.*?)\]\s*\)", text, re.S)
            require([int(page) for page, _ in records] == list(range(1, pages + 1)),
                    f"Invalid page coverage for {layout}")
            for page, record in records:
                verse, word = next((int(v), int(w)) for v, w in re.findall(
                    r"Line\((-?\d+)\s*,\s*(-?\d+)\)", record) if int(v) >= 0)
                require(0 <= word < len(raw_verses[verse]), f"Invalid first word on page {page}")
                # Slots can include verse-number glyphs. Count only Arabic words before each slot.
                preceding = sum(bool(letters(token)) for token in raw_verses[verse][:word])
                if preceding == len(words[verse]):
                    verse, preceding = verse + 1, 0
                writer.writerow((layout, page, *refs[verse], preceding + 1))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 extract_layout_inputs.py PATH_TO_PUBLIC_SOURCE_FILES")
    extract(Path(sys.argv[1]))
