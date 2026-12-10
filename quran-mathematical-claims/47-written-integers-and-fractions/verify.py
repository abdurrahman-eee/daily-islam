"""Recompute this claim from documented inputs and counting rules."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from collections import defaultdict

from quran import Audit, annotations

audit = Audit(__file__)
numbers = (
    (1, (2, 163), "wa`Hid"), (2, (9, 40), "{vonayon"),
    (3, (4, 171), "vala`vap"), (4, (2, 260), ">arobaEap"),
    (5, (18, 22), "xamosap"), (6, (7, 54), "sit~ap"),
    (7, (2, 29), "saboE"), (8, (69, 17), "vama`niyap"),
    (9, (17, 101), "tisoE"), (10, (7, 142), "Ea$or"),
    (11, (12, 4), ">aHad Ea$ar"), (12, (9, 36), "{vonayon Ea$ar"),
    (19, (74, 30), "tisoEap Ea$ar"), (20, (8, 65), "Ei$oruwn"),
    (30, (7, 142), "vala`v"), (40, (2, 51), ">arobaE"),
    (50, (29, 14), "xamosiyn"), (60, (58, 4), "sit~iyn"),
    (70, (9, 80), "saboE"), (80, (24, 4), "vama`niyn"),
    (99, (38, 23), "tisoE tisoE"), (100, (2, 259), "miA}ap"),
    (200, (8, 65), "miA}ap"), (300, (18, 25), "vala`v miA}ap"),
    (1000, (32, 5), ">alof"), (2000, (8, 66), ">alof"),
    (3000, (3, 124), "vala`vap >alof"), (5000, (3, 125), "xamosap >alof"),
    (50000, (70, 4), "xamosiyn >alof"), (100000, (37, 147), "miA}ap >alof"),
)
fractions = (
    ("1/10", (34, 45), "miEo$aAr"), ("1/8", (4, 12), "v~umun"),
    ("1/6", (4, 11), "s~udus"), ("1/5", (8, 41), "xumus"),
    ("1/4", (4, 12), "r~ubuE"), ("1/3", (4, 11), "v~uluv"),
    ("1/2", (4, 11), "niSof"), ("2/3", (4, 11), "v~uluv"),
)
selected_positions = {30: 3, 40: 4, 70: 10, 100: 19, 200: 13, 1000: 14, 2000: 21, "2/3": 15}
by_verse = defaultdict(list)
for row in annotations():
    by_verse[row.ref[:2]].append(row)

def hits(value, ref, sequence):
    words = sequence.split()
    rows = by_verse[ref]
    for index, row in enumerate(rows):
        if value in selected_positions and row.word != selected_positions[value]:
            continue
        block = rows[index:index + len(words)]
        if [r.lemma for r in block] != words:
            continue
        if [r.word for r in block] != list(range(row.word, row.word + len(words))):
            continue
        return block
    return ()

checked_numbers = []
for value, ref, sequence in (*numbers, *fractions):
    evidence = hits(value, ref, sequence)
    audit.words(f"{value} anchor at {ref[0]}:{ref[1]}", evidence, len(sequence.split()))
    if type(value) is int and evidence:
        checked_numbers.append(value)
audit.measure("Integer values with a matching anchor", len(set(checked_numbers)), 30)
audit.measure("Sum of integers with matching anchors", sum(set(checked_numbers)), 162146)
audit.measure("Fraction values with a matching anchor",
              sum(bool(hits(*entry)) for entry in fractions), 8)
audit.save()
