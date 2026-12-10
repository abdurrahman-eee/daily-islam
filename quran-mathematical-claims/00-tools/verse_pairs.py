"""Index equal written verses across distinct chapters."""

from collections import defaultdict
from itertools import combinations

from quran import require, tokens

BASMALA = ("بسم", "الله", "الرحمن", "الرحيم")
CREATION_ACCOUNTS = {2: (30, 39), 7: (11, 27), 15: (28, 44), 17: (61, 65), 18: (50, 50),
                     20: (115, 123), 38: (71, 85)}


def reading_keys(rows, mode):
    keys = {}
    for row in rows:
        words = tuple(tokens(row.text, mode=mode))
        if row.chapter != 1 and row.native_verse == 1 and tuple(tokens(row.text)[:4]) == BASMALA:
            words = words[4:]
        require(words, f"Empty numbered verse {row.chapter}:{row.native_verse}")
        keys[row.chapter, row.native_verse] = words
    return keys


def matching_edges(keys):
    occurrences = defaultdict(list)
    for (chapter, verse), key in sorted(keys.items()):
        occurrences[key].append((chapter, verse))
    edges = defaultdict(list)
    for refs in occurrences.values():
        for (a, v), (b, w) in combinations(refs, 2):
            if a != b:
                edges[a, b].append((v, w))
    return {pair: sorted(matches) for pair, matches in edges.items()}
