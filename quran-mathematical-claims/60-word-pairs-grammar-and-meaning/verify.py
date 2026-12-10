"""Replicate word pairs at the spelling, lemma, and context levels."""

import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "00-tools"))

from quran import Audit, EDITIONS, annotations, find, require, scripture, tokens, verse_body


PUBLISHED_FILE = Path(__file__).parent / "sources" / "tanzil-uthmani-1.1.txt"
PUBLISHED_SHA256 = "93b92becc79bccf1ee0b1650c883531f1e661e0f71e36ac31554707904cb8241"

# Attached prefixes are explicit full-token spellings. The text search never
# adds token boundaries or derives a match from a Corpus annotation.
NAME_FORMS = {
    "Adam": ({"آدم", "ءادم", "ادم"}, {"لآدم", "لءادم", "لادم", "يادم", "ويادم"}),
    "Jesus": ({"عيسى"}, {"وعيسى", "بعيسى", "يعيسى"}),
}
SOURCE_STRIP = re.compile(r"[\u064B-\u065F\u0670\u0640]")
MESSENGER_SEARCH = ("رسل", "رسول", "ارسل", "أرسل", "رسال", "مرسل")


def edition_verses():
    """Load the exact input of the published 510-counter."""
    payload = PUBLISHED_FILE.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == PUBLISHED_SHA256, "Published input hash mismatch")
    source = defaultdict(dict)
    for line in payload.decode("utf-8-sig").splitlines():
        if line[:1].isdigit():
            c, v, text = line.split("|", 2)
            source[int(c)][int(v)] = text
    require({c: list(rows) for c, rows in source.items()}
            == {c: list(rows) for c, rows in scripture("Uthmani").items()},
            "Published verse IDs differ from the shared edition")
    return {**{name: scripture(name) for name in EDITIONS}, "Published Uthmani 1.1": source}


def verse_counts(rows):
    return Counter(row.ref[:2] for row in rows)


def previous_lemma(row, index, *lemmas):
    return any(item.lemma in lemmas for item in index.get((row.chapter, row.verse, row.word - 1), ()))


def at_verses(rows, *refs):
    return [row for row in rows if row.ref[:2] in refs]


def names(audit, editions, index):
    adam = find("A^dam", tags=("PN",))
    jesus = find("EiysaY", tags=("PN",))
    for name, rows in (("Adam", adam), ("Jesus", jesus)):
        audit.words(f"{name}: proper-name lemma", rows, 25)
        bare, attached = NAME_FORMS[name]
        expected_verses = verse_counts(rows)
        for edition, chapters in editions.items():
            basic, expanded = [], []
            for c, verses in chapters.items():
                for v, text in verses.items():
                    if edition in EDITIONS:
                        text = verse_body(edition, c, v)
                    for i, word in enumerate(tokens(text), 1):
                        hit = (c, v, i, word)
                        if word in bare:
                            basic.append(hit)
                        if word in bare or word in attached:
                            expanded.append(hit)
            for label, hits, target in (("bare spellings", basic, None), ("plus listed clitics", expanded, 25)):
                rule = f"{edition}, {name}: {label}"
                audit.measure(rule, len(hits), target)
                audit.hits.extend((rule, edition, *hit, "") for hit in hits)
            audit.measure(f"{edition}, {name}: expanded matches agree with Corpus verse distribution",
                          expected_verses == Counter(hit[:2] for hit in expanded), True)
    adam_relatives = [r for r in adam if previous_lemma(r, index, "bunaY~", "{bon")]
    audit.words("Adam in an adjacent sons/children of Adam expression", adam_relatives)
    audit.words("Adam name after removing those relational expressions",
                [r for r in adam if r not in adam_relatives])
    messiah = find("masiyH", tags=("PN",))
    audit.words("Jesus name or Messiah title, counting each token", jesus + messiah)
    name_verses, title_verses = verse_counts(jesus), verse_counts(messiah)
    audit.measure("Distinct verses with Jesus name or Messiah title", len(name_verses | title_verses))
    audit.measure("Verses with both Jesus name and Messiah title", len(name_verses & title_verses))


def world_and_hereafter(audit, index):
    world = find("d~unoyaA", definite=True, features=("FS",))
    after = find("A^xir", definite=True, features=("FS",))
    for label, rows in (("al-dunyā", world), ("al-ākhirah", after)):
        audit.words(f"{label}: definite feminine singular lemma", rows, 115)
        for tag in ("N", "ADJ"):
            audit.words(f"{label}: corpus {tag} tag", [r for r in rows if r.tag == tag])
    sky = [r for r in world if previous_lemma(r, index, "samaA^'")]
    bank = [r for r in world if previous_lemma(r, index, "Eudowap")]
    creed = [r for r in after if previous_lemma(r, index, "mil~ap")]
    latter = at_verses(after, (17, 7))
    for label, rows in (("al-dunyā following sky/heaven", sky), ("al-dunyā following bank", bank),
                        ("al-ākhirah following creed at 38:7", creed),
                        ("al-ākhirah in latter promise context at 17:7", latter)):
        audit.words(label, rows)
    audit.words("al-dunyā after removing the three sky and one bank contexts",
                [r for r in world if r not in sky and r not in bank])
    audit.words("al-ākhirah after removing the creed context", [r for r in after if r not in creed])
    audit.words("al-ākhirah after also removing the 17:7 context",
                [r for r in after if r not in creed and r not in latter])
    audit.measure("Verses containing both selected lemmas", len(verse_counts(world) & verse_counts(after)))
    audit.words("al-ākhirah immediately after al-dunyā",
                [r for r in after if previous_lemma(r, index, "d~unoyaA")])


def angels_and_devils(audit):
    for label, lemma, root in (("malak", "malak", "mlk"), ("shayṭān", "$ayoTa`n", "$Tn")):
        rows = find(lemma)
        audit.words(f"{label}: all grammatical numbers", rows, 88)
        for number, feature in (("singular", "M"), ("dual", "MD"), ("plural", "MP")):
            audit.words(f"{label}: {number} tag", [r for r in rows if feature in r.features])
        audit.words(f"{label}: tagged common noun N", [r for r in rows if r.tag == "N"])
        audit.words(f"{label}: tagged proper noun PN", [r for r in rows if r.tag == "PN"])
        audit.words(f"{label}: with article", [r for r in rows if r.definite])
        audit.words(f"{label}: suffix possessive", [r for r in rows if r.possessive])
        audit.measure(f"{label}: distinct verses", len(verse_counts(rows)))
        audit.words(f"{label}: full root {root}", find(root=root))
    audit.words("shayṭān in the human and jinn devils expression", at_verses(find("$ayoTa`n"), (6, 112)))
    audit.words("malak dual at 2:102", at_verses(find("malak", features=("MD",)), (2, 102)))


def man_and_woman(audit):
    for label, lemma, number, plural in (("rajul", "rajul", "M", "rijaAl"),
                                         ("imraʾah", "{mora>at", "F", "nisaA^'")):
        items = find(lemma, tags=("N",))
        singular = [r for r in items if number in r.features]
        audit.words(f"{label}: singular", singular, 24)
        audit.words(f"{label}: singular with a possessive suffix", [r for r in singular if r.possessive])
        audit.words(f"{label}: singular without a possessive suffix", [r for r in singular if not r.possessive])
        audit.words(f"{label}: singular with explicit indefinite tag", [r for r in singular if "INDEF" in r.features])
        audit.words(f"{label}: dual", [r for r in items if f"{number}D" in r.features])
        audit.words(f"{label}: singular/dual lemma plus separate plural lemma {plural}",
                    find(lemma, plural, tags=("N",)))
    audit.words("rijāl forms used in on-foot contrast", at_verses(find("rijaAl"), (2, 239), (22, 27)))
    audit.words("imraʾah in the construct wife of al-ʿAzīz", at_verses(find("{mora>at"), (12, 30), (12, 51)))


def life_and_death(audit):
    for label, lemma, root in (("Life", "Hayaw`p", "Hyy"), ("Death", "mawot", "mwt")):
        audit.words(f"{label}: core noun lemma", find(lemma, tags=("N",)), 145)
        for tag in ("N", "V", "ADJ"):
            audit.words(f"{label}: all root tokens with {tag} tag", find(root=root, tags=(tag,)))
        audit.words(f"{label}: all root tokens", find(root=root), 145)
    audit.words("Root Hyy in greeting, serpent, or modesty examples",
                at_verses(find(root="Hyy"), (4, 86), (20, 20), (28, 25)))
    audit.words("Root mwt carrion/dead flesh form", find("mayotap"))


def source_messenger_hits(chapters):
    """Reimplement the publication's substring test with its stripping rule."""
    included, excluded = [], []
    for c, verses in chapters.items():
        for v, verse in verses.items():
            for i, raw in enumerate(verse.split(), 1):
                word = SOURCE_STRIP.sub("", raw)
                if any(form in word for form in MESSENGER_SEARCH):
                    (excluded if "رسال" in word else included).append((c, v, i, word))
    return included, excluded


def messengers(audit, editions):
    root = find(root="rsl")
    for edition, chapters in editions.items():
        included, excluded = source_messenger_hits(chapters)
        rule = f"{edition}: published substring total labelled messenger nouns"
        audit.measure(rule, len(included), 510)
        excluded_rule = f"{edition}: tokens excluded by the رسال substring"
        audit.measure(excluded_rule, len(excluded))
        audit.hits.extend((rule, edition, *hit, "") for hit in included)
        audit.hits.extend((excluded_rule, edition, *hit, "") for hit in excluded)
        audit.measure(f"{edition}: unfiltered substring tally agrees with full R-S-L root by verse",
                      Counter(hit[:2] for hit in included + excluded) == verse_counts(root), True)
    rasul = find("rasuwl", tags=("N",))
    audit.words("rasūl: the Corpus messenger noun lemma", rasul, 510)
    audit.words("R-S-L root, all tags", root)
    for tag in ("N", "V", "ADJ"):
        audit.words(f"R-S-L root, {tag} tag", find(root="rsl", tags=(tag,)))
    audit.words("Corpus message noun lemmas, risālah and risālāt", find("risaAlap", "risa`la`t"))
    audit.words("R-S-L tokens at 21:25, with a send verb and a messenger noun",
                at_verses(find(root="rsl"), (21, 25)))
    audit.words("rasūl in court messenger and angelic messenger contexts",
                at_verses(rasul, (12, 50), (19, 19), (22, 75)))


def main():
    audit = Audit(__file__)
    editions = edition_verses()
    index = defaultdict(list)
    for row in annotations():
        index[row.ref].append(row)
    names(audit, editions, index)
    world_and_hereafter(audit, index)
    angels_and_devils(audit)
    man_and_woman(audit)
    life_and_death(audit)
    messengers(audit, editions)
    audit.save()


if __name__ == "__main__":
    main()
