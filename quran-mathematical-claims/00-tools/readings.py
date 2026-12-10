"""Load the pinned Arabic text snapshots used in cross-reading audits."""

import hashlib
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from quran import ROOT, require, scripture

EXTRA_TANZIL = (
    ("Tanzil Uthmani 1.1", "60-word-pairs-grammar-and-meaning/sources/tanzil-uthmani-1.1.txt",
     "93b92becc79bccf1ee0b1650c883531f1e661e0f71e36ac31554707904cb8241"),
    ("Tanzil Uthmani Minimal 1.1", "61-orthography-and-letter-counts/sources/quran-uthmani-minimal-1.1.txt",
     "b58872d2c299d718b49098605749f79d3463bfa8989e8045fb15aff5fd3a645c"),
)
QURANPEDIA = (
    ("QPC Ḥafṣ", "qpc-hafs"), ("Ḥafṣ Nastaliq transcription", "hafs-nastaliq"),
    ("Warsh", "warsh"), ("Qālūn", "qalun"), ("Shuʿbah", "shubah"),
    ("Al-Dūrī from Abū ʿAmr", "duri"), ("Al-Sūsī", "susi"),
)
QURANPEDIA_METADATA_SHA = "117045528f8ab07e21f702d45437d1b7e8c9ed22ab580574df0b9b7db06c7723"
TANZIL_METADATA_SHA = "8867c1d88191472adec9db694b3cd9f135b1a2ef580574d32cf888dcb22c5c7a"


@dataclass(frozen=True)
class ReadingVerse:
    chapter: int
    native_verse: int
    hafs_verses: tuple[int, ...]
    text: str


def checked_bytes(path, expected):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f"SHA-256 mismatch for {path.name}")
    return data


def tanzil_metadata():
    path = ROOT / "70-numerical-miracles-site-claims" / "sources" / "tanzil-quran-metadata.xml"
    return ET.fromstring(checked_bytes(path, TANZIL_METADATA_SHA))


def reading_inputs():
    for edition, display in (("Uthmani", "Tanzil Uthmani 1.0.2"), ("Simple Plain", "Tanzil Simple Plain 1.1")):
        yield display, [ReadingVerse(c, v, (v,), arabic)
                        for c, verses in scripture(edition).items() for v, arabic in verses.items()]

    hafs = scripture("Uthmani")
    hafs_refs = {(chapter, verse) for chapter, verses in hafs.items() for verse in verses}
    for label, file, sha in EXTRA_TANZIL:
        rows = []
        for line in checked_bytes(ROOT / file, sha).decode("utf-8").splitlines():
            if line[:1].isdigit():
                c, v, arabic = line.split("|", 2)
                rows.append(ReadingVerse(int(c), int(v), (int(v),), arabic))
        require(len(rows) == len(hafs_refs) and {(row.chapter, row.native_verse) for row in rows} == hafs_refs,
                f"Verse coverage mismatch for {label}")
        yield label, rows

    source_dir = ROOT / "67-recitations-and-verse-numbering" / "sources"
    metadata = json.loads(checked_bytes(source_dir / "upstream-sources.json", QURANPEDIA_METADATA_SHA))
    digests = {Path(row["path"]).stem: row["sha256"] for row in metadata
               if row["path"].startswith("data/quranpedia/")}
    for label, key in QURANPEDIA:
        data = json.loads(checked_bytes(source_dir / f"{key}.json", digests[key]))
        require(set(map(int, data)) == set(hafs), f"Chapter coverage mismatch for {label}")
        rows = []
        for chapter in sorted(hafs):
            for verse, row in enumerate(data[str(chapter)], 1):
                mapping = tuple(row["number_in_hafs"])
                require(row["chapter"] == chapter and row["verse"] == verse and mapping
                        and set(mapping) <= hafs[chapter].keys(), f"Invalid coordinates for {label}")
                rows.append(ReadingVerse(chapter, verse, mapping, row["text"]))
        yield label, rows
