"""Recheck the red-ink coordinates in the pinned Hüsrev mushaf page scan."""

import csv
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path

SCAN_SHA256 = "702d11be627540f803cd80bcbdb1bf92840a9b35e98e098ad7757f32593d5cc1"
TABLE = Path(__file__).resolve().parent / "sources" / "husrev-scan-48.tsv"


def main(image_path):
    from PIL import Image

    data = image_path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SCAN_SHA256:
        raise ValueError("Use the pinned eMushaf image 48.png")
    with Image.open(io.BytesIO(data)) as source:
        image = source.convert("RGB")
    columns = defaultdict(list)
    with TABLE.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            left, top, right, bottom = (int(row[key]) for key in
                                        ("crop_left", "crop_top", "crop_right", "crop_bottom"))
            red = []
            for y in range(top, bottom):
                for x in range(left, right):
                    r, g, b = image.getpixel((x, y))
                    if r >= 120 and r - g >= 70 and r - b >= 25:
                        red.append((x, y))
            xs, ys = zip(*red)
            measured = (min(xs), min(ys), max(xs), max(ys), len(red))
            expected = tuple(int(row[key]) for key in
                             ("ink_left", "ink_top", "ink_right", "ink_bottom", "red_pixels"))
            if measured != expected:
                raise ValueError(f"{row['verse_word']}: expected {expected}, observed {measured}")
            columns[row["column"]].append(set(xs))
            print(row["verse_word"], measured)
    for column, expected in (("left", 61), ("middle", 63), ("right", 43)):
        shared = set.intersection(*columns[column])
        if len(shared) != expected:
            raise ValueError(f"{column}: expected {expected} shared x coordinates, observed {len(shared)}")
        print(column, len(shared), f"shared x coordinates between {min(shared)} and {max(shared)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 measure_scan.py PATH_TO_PINNED_48_PNG")
    main(Path(sys.argv[1]))
