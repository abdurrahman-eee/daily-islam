"""Test morphological, syntactic, and contextual rules for the land/sea claim."""

import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, find, letters, require, scripture, tokens, verse_body


# Word-level contextual labels, checked against each verse and the Corpus glosses.
LAND = {
    (5, 96, 12), (6, 59, 11), (6, 63, 6), (6, 97, 10), (10, 22, 5),
    (17, 67, 14), (17, 68, 6), (17, 70, 7), (27, 63, 5), (29, 65, 13),
    (30, 41, 4), (31, 32, 13),
}
DIVINE_TITLE = {(52, 28, 8)}
DUTIFUL = {(19, 14, 1), (19, 32, 1), (80, 16, 2)}
RIGHTEOUS = {
    (3, 193, 20), (3, 198, 21), (76, 5, 2), (82, 13, 2), (83, 18, 4), (83, 22, 2),
}
YAMM_RIVER = {(20, 39, 7), (20, 39, 9), (28, 7, 12)}
YAMM_SEA = {(7, 136, 5), (20, 78, 6), (20, 97, 27), (28, 40, 5), (51, 40, 5)}
FIGURATIVE_FRAMES = {(18, 109), (24, 40), (31, 27)}
CASES = {"ِ": "GEN", "َ": "ACC", "ُ": "NOM"}


def count_by_verse(rows):
    return Counter(row.ref[:2] for row in rows)


def refs_text(refs):
    return ", ".join(":".join(map(str, ref)) for ref in sorted(refs))


def covered(rows, groups):
    refs = {row.ref for row in rows}
    listed = [ref for group in groups for ref in group]
    require(len(set(listed)) == len(listed) and set(listed) == refs,
            "Contextual labels must cover the selected lemma exactly once")


def corpus_cases(rows):
    observed = Counter()
    for row in rows:
        case = row.features.intersection(CASES.values())
        require(len(case) == 1, f"Missing or ambiguous case at {row.ref}")
        observed[(*row.ref[:2], row.lemma, next(iter(case)))] += 1
    return observed


def text_cases(edition):
    observed = Counter()
    hits = []
    duals = Counter()
    data = scripture(edition)
    for c, verses in data.items():
        for v in verses:
            verse = verse_body(edition, c, v)
            for w, token in enumerate(tokens(verse, mode="written"), 1):
                spelling = letters(token)
                if spelling in ("البحران", "البحرين"):
                    duals[c, v, spelling] += 1
                if spelling == "البر":
                    preceding_ra = token.partition("ب")[2].partition("ر")[0]
                    if "ِ" in preceding_ra:
                        continue
                    require("َ" in preceding_ra, f"No identifying bāʾ vowel in {edition} {c}:{v}")
                    lemma = "bar~"
                elif spelling in ("البحر", "والبحر"):
                    lemma = "baHor"
                else:
                    continue
                _, _, final_marks = token.rpartition("ر")
                case = {CASES[mark] for mark in final_marks if mark in CASES}
                require(len(case) == 1, f"Missing or ambiguous case in {edition} {c}:{v}")
                observed[c, v, lemma, next(iter(case))] += 1
                hits.append((f"{edition}: case-vowel cross-check", edition, c, v, w, token, lemma))
    return observed, hits, duals


def main():
    audit = Audit(__file__)
    barr = find("bar~")
    bahr = find("baHor")
    yamm = find("yam~")
    yabas = find("yabas")
    barr_singular = find("bar~", tags=("N",), features=("M",))
    bahr_singular = find("baHor", tags=("N",), features=("M",))
    barr_definite = tuple(row for row in barr_singular if row.definite)
    bahr_definite = tuple(row for row in bahr_singular if row.definite)
    bahr_dual = find("baHor", features=("MD",))

    covered(barr, (LAND, DIVINE_TITLE, DUTIFUL, RIGHTEOUS))
    covered(yamm, (YAMM_RIVER, YAMM_SEA))
    land = tuple(row for row in barr if row.ref in LAND)
    yamm_sea = tuple(row for row in yamm if row.ref in YAMM_SEA)

    audit.words("Geographical al-barr in context", land)
    audit.words("Al-barr as a divine title", (row for row in barr if row.ref in DIVINE_TITLE))
    audit.words("Barr or bararah describing dutifulness", (row for row in barr if row.ref in DUTIFUL))
    audit.words("Al-abrār referring to the righteous", (row for row in barr if row.ref in RIGHTEOUS))
    audit.words("Al-birr (righteousness), a distinct lemma", find("bir~"))
    audit.words("Baḥr singular without the article", (row for row in bahr_singular if not row.definite))
    audit.words("Baḥr dual tokens", bahr_dual)
    audit.words("Baḥr plural tokens", find("baHor", features=("MP",)))
    audit.words("Yamm glossed as river", (row for row in yamm if row.ref in YAMM_RIVER))
    audit.words("Yamm glossed as sea", yamm_sea)
    audit.words("Arḍ tokens across earth, ground and land senses", find(">aroD"))
    audit.words("Yabas referring to the dry path through the sea", yabas)

    comparisons = (
        ("Article-bearing singular noun forms", barr_definite, bahr_definite),
        ("Singular nouns with or without the article", barr_singular, bahr_singular),
        ("Article-bearing forms across grammatical numbers",
         tuple(row for row in barr if row.definite), tuple(row for row in bahr if row.definite)),
        ("All inflections tagged with each lemma", barr, bahr),
        ("All annotations with each root", find(root="brr"), find(root="bHr")),
        ("Geographical barr and article-bearing singular baḥr", land, bahr_definite),
        ("Geographical barr and baḥr across grammatical numbers", land, bahr),
        ("Geographical barr and baḥr outside the three selected simile or comparison verses",
         land, tuple(row for row in bahr if row.ref[:2] not in FIGURATIVE_FRAMES)),
        ("Geographical barr plus the dry-path adjective and singular al-baḥr",
         land + yabas, bahr_definite),
        ("Geographical barr and baḥr plus sea-glossed yamm", land, bahr + yamm_sea),
    )
    for label, left, right in comparisons:
        audit.measure(label, f"{len(left)}:{len(right)}", "13:32")

    for case in ("GEN", "ACC", "NOM"):
        left = tuple(row for row in barr_definite if case in row.features)
        right = tuple(row for row in bahr_definite if case in row.features)
        audit.measure(f"Same case and article-bearing singular rule, {case}",
                      f"{len(left)}:{len(right)}")

    sea_by_ref = {row.ref: row for row in bahr_definite}
    shared = count_by_verse(land).keys() & count_by_verse(bahr_definite).keys()
    audit.words("Land-side tokens in a shared verse",
                (row for row in land if row.ref[:2] in shared))
    audit.words("Sea-side tokens in a shared verse",
                (row for row in bahr_definite if row.ref[:2] in shared))
    audit.measure("Shared verse references", refs_text(shared))
    coordinated = []
    for left in land:
        sea = sea_by_ref.get((left.chapter, left.verse, left.word + 1))
        if sea and sea.form.startswith("wa{lo"):
            coordinated.append((left, sea))
    audit.words("First word of adjacent al-barr wa-l-baḥr",
                (left for left, _ in coordinated))
    audit.words("Second word of adjacent al-barr wa-l-baḥr",
                (right for _, right in coordinated))
    audit.measure("Adjacent coordinated phrase verse references",
                  refs_text({left.ref[:2] for left, _ in coordinated}))

    expected_cases = corpus_cases(barr_definite + bahr_definite)
    expected_duals = Counter(
        (*row.ref[:2], "البحران" if row.form.endswith("aAni") else "البحرين")
        for row in bahr_dual
    )
    for edition in EDITIONS:
        observed, hits, duals = text_cases(edition)
        audit.hits.extend(hits)
        audit.measure(f"{edition}: article-bearing singular verse, lemma and case counts match Corpus",
                      observed == expected_cases, True)
        audit.measure(f"{edition}: dual verse and suffix counts match Corpus word forms",
                      duals == expected_duals, True)

    # The dual spelling distinguishes nominative from the shared oblique ending.
    # Accusative versus genitive for an oblique form is a separate syntactic judgment.
    conflicts = [row for row in bahr_dual
                 if ("NOM" in row.features) != row.form.endswith("aAni")]
    audit.words("Corpus dual case tags conflicting with the dual surface suffix", conflicts)
    audit.measure("Conflicting word references", refs_text({row.ref for row in conflicts}))
    audit.words("Baḥr-family token excluded from the sea lemma", find("baHiyrap"))
    audit.save()


if __name__ == "__main__":
    main()
