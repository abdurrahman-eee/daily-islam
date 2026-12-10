# Quran land and sea word-count audit

The **13:32 ratio is reproducible for particular counting rules**. The definite singular form **الْبَرّ** (*al-barr*) occurs 13 times, with **12 land uses** and one divine epithet in 52:28. The definite singular form **الْبَحْر** (*al-baḥr*) occurs **32 times** when words with attached **و** (*wa-*) are included. The 32/45 share is close to the reported water coverage of Earth. The ratio supplies no mathematical link between word frequency and surface area.

## Claim tested

The proposed count is 13 references to land and 32 to sea, for a total of 45. The corresponding percentages are 13 ÷ 45 × 100 = **28.888888889%** and 32 ÷ 45 × 100 = **71.111111111%** when rounded to nine decimal places. The exact shares add to 100% because (13 + 32) ÷ 45 = 1.

## What the Arabic shows

- **Quran 30:41** contains **فِي الْبَرِّ وَالْبَحْرِ**, “on land and at sea.” This is a clear land sense. The sea token carries an attached **و**, so a search for the standalone spelling misses it. [Quran 30:41](https://quran.com/30/41)
- **Quran 52:28** contains **إِنَّهُ هُوَ الْبَرُّ الرَّحِيمُ**, where **الْبَرُّ** is a divine epithet. The Corpus gloss is “the Most Kind.” Counting only the land sense gives **12:32**, or **27.27% land and 72.73% sea** within that word selection. [Quran 52:28](https://quran.com/52/28) · [Corpus analysis](https://corpus.quran.com/wordmorphology.jsp?location=(52:28:8))
- **Quran 20:77** describes a dry path through the sea. Adding **يَبَسًا** (*yabasan*, “dry”) as a separate land-side expression also produces **13:32**, while retaining only definite singular forms on the sea side. [Quran 20:77](https://quran.com/20/77) · [Corpus analysis](https://corpus.quran.com/wordmorphology.jsp?location=(20:77:13))
- **Quran 24:40** uses **بَحْرٍ**, an indefinite singular meaning “a sea.” Including it gives 33 singular sea tokens. Including the dual and plural gives 41 tokens of the lemma **بَحْر**. **Quran 18:109** uses the definite singular twice, so counting verses gives 31 instead of 32. [Quran 24:40](https://quran.com/24/40) · [Quran 18:109](https://quran.com/18/109) · [Corpus root dictionary](https://corpus.quran.com/qurandictionary.jsp?q=bHr)

The USGS reports that **about 71% of Earth's surface is water-covered**, which is the quantity closest to the proposed 71.11%. The Quran ratio measures a share of selected tokens. The USGS figure measures a share of surface area and is rounded. Exact agreement would require a defined measurement and precision. The seven counting rules in the results show why a rule chosen or adjusted after observing the totals cannot establish a prediction. [USGS water coverage](https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth)

## Reproduce the counts

Run from this folder with Python 3.10 or later. The script uses only the standard library and makes no network requests.

```sh
python3 verify.py
```

It verifies SHA-256 checksums, checks the corpus covers 114 chapters and 6,236 verses, and compares the Arabic spelling searches against the corpus annotations verse by verse. The Arabic searches preserve the vowel distinction between *al-barr* and *al-birr* (“righteousness”), which share the same unvocalized spelling. The report also tests standalone spelling, grammatical number, and counting verses in place of tokens.

- [Results table](results/summary.md) lists the counts and exact counting rules.
- [Occurrence table](results/occurrences.tsv) lists 550 annotated rows for the relevant roots, with one-based chapter, verse, and word positions. The corpus spells Arabic using its extended Buckwalter transliteration. Filter the `group` column for `barr_land`, `barr_divine`, and `bahr_definite` to reconstruct the headline counts.
- [Source notes and downloads](sources/README.md) identifies the bundled Arabic text files, linguistic annotations, and the additional check against the Corpus maintainers' own repository.

## References

1. **Tanzil Quran Text, Uthmani v1.0.2**. The Arabic edition carries verse numbers and the original Tanzil attribution notice. Retrieved via Git as `quran-uthmani.txt` at revision `0a6938804e7ea60f387408d7d11b549ba3801062`. [Bundled Arabic text](sources/quran-uthmani-1.0.2.txt) · [Git mirror](https://github.com/cchartm16/quran) · [Tanzil Project](https://tanzil.net/download/)
2. **Tanzil Quran Text, Simple Plain v1.1**. An alternate Arabic orthography for the same Quran text, with verse numbers and the original Tanzil attribution notice. [Bundled Arabic text](sources/quran-simple-plain-1.1.txt) · [Pinned mirror download](https://raw.githubusercontent.com/ieasybooks/quran-detect-rs/ef176c0ee3fffe72c05d4f92bf45f1f7586055f5/crates/quran-detect/data/tanzil/quran-simple-plain.txt) · [Tanzil Project text license](https://tanzil.net/docs/text_license)
3. **Quranic Arabic Corpus, morphology v0.4**, by Kais Dukes. The tab-delimited dataset includes the Quran word and segment locations, part-of-speech tags, roots, lemmas and grammatical features. The original corpus and Tanzil notices are in the file. [Bundled morphology dataset](sources/quranic-corpus-morphology-0.4.txt) · [Pinned CLTK mirror download](https://raw.githubusercontent.com/cltk/arabic_morphology_quranic-corpus/b5abd4d8fadd775f3329f34cbe10531fac71e391/quranic-corpus-morphology-0.4.txt) · [Quranic Arabic Corpus downloads](https://corpus.quran.com/download/)
4. **Quranic Arabic Corpus maintainer repository**. Its word-level morphology has 77,429 rows. Using the aligned word order, the maintainer file and the v0.4 source yielded identical chapter, verse, and word positions for all 13 definite singular *al-barr* tokens and all 32 definite singular *al-baḥr* tokens. The accompanying glosses identify 52:28 as “the Most Kind” and 20:77 as “dry.” These checks were run using the pinned revision below. The three bundled input files suffice for the offline script. [Maintainer morphology](https://github.com/kaisdukes/quranic-corpus-api/blob/17a9062416eccc332111ef3e84f74072d709e187/src/main/resources/data/morphology.txt) · [Maintainer word glosses](https://github.com/kaisdukes/quranic-corpus-api/blob/17a9062416eccc332111ef3e84f74072d709e187/src/main/resources/data/translation/word-by-word.txt)
5. **Quranic Arabic Corpus root dictionaries** document the related vocabulary used to check the distinction between roots, lemmas, and meanings. [B-R-R](https://corpus.quran.com/qurandictionary.jsp?q=brr) · [B-Ḥ-R](https://corpus.quran.com/qurandictionary.jsp?q=bHr) · [ʾ-R-Ḍ](https://corpus.quran.com/qurandictionary.jsp?q=ArD) · [Y-B-S](https://corpus.quran.com/qurandictionary.jsp?q=ybs) · [Y-M-M](https://corpus.quran.com/qurandictionary.jsp?q=ymm)
6. **U.S. Geological Survey, Water Science School.** “How Much Water is There on Earth?” supplies the rounded estimate of about 71% water coverage used for comparison. [USGS](https://www.usgs.gov/special-topics/water-science-school/science/how-much-water-there-earth)

The source files retain their copyright and license notices. The cloud network blocked direct downloads from Tanzil and the Corpus site, so the audit uses the pinned copies listed above. [Source records](sources/README.md) · [SHA-256 checksums](sources/SHA256SUMS)

### Quran verse and word references

Each row identifies a token as chapter:verse:word using the Quranic Arabic Corpus numbering. The verse link opens the surrounding Arabic text and the word link opens the token's morphology.

#### Definite singular al-barr (13 tokens)

Twelve land uses and one divine epithet.

| Reference | Use or grammatical form | Attached wāw | Sources |
|---|---|---|---|
| 5:96:12 | Land | — | [Verse](https://quran.com/5/96) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%285:96:12%29) |
| 6:59:11 | Land | — | [Verse](https://quran.com/6/59) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:59:11%29) |
| 6:63:6 | Land | — | [Verse](https://quran.com/6/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:63:6%29) |
| 6:97:10 | Land | — | [Verse](https://quran.com/6/97) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:97:10%29) |
| 10:22:5 | Land | — | [Verse](https://quran.com/10/22) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2810:22:5%29) |
| 17:67:14 | Land | — | [Verse](https://quran.com/17/67) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:67:14%29) |
| 17:68:6 | Land | — | [Verse](https://quran.com/17/68) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:68:6%29) |
| 17:70:7 | Land | — | [Verse](https://quran.com/17/70) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:70:7%29) |
| 27:63:5 | Land | — | [Verse](https://quran.com/27/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2827:63:5%29) |
| 29:65:13 | Land | — | [Verse](https://quran.com/29/65) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2829:65:13%29) |
| 30:41:4 | Land | — | [Verse](https://quran.com/30/41) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2830:41:4%29) |
| 31:32:13 | Land | — | [Verse](https://quran.com/31/32) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2831:32:13%29) |
| 52:28:8 | Divine epithet | — | [Verse](https://quran.com/52/28) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2852:28:8%29) |

#### Definite singular al-baḥr (32 tokens)

The attached wāw column identifies the nine matches beginning with وَ. Quran 18:109 contributes two tokens.

| Reference | Use or grammatical form | Attached wāw | Sources |
|---|---|---|---|
| 2:50:4 | Definite singular sea | — | [Verse](https://quran.com/2/50) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%282:50:4%29) |
| 2:164:13 | Definite singular sea | — | [Verse](https://quran.com/2/164) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%282:164:13%29) |
| 5:96:4 | Definite singular sea | — | [Verse](https://quran.com/5/96) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%285:96:4%29) |
| 6:59:12 | Definite singular sea | Yes | [Verse](https://quran.com/6/59) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:59:12%29) |
| 6:63:7 | Definite singular sea | Yes | [Verse](https://quran.com/6/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:63:7%29) |
| 6:97:11 | Definite singular sea | Yes | [Verse](https://quran.com/6/97) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%286:97:11%29) |
| 7:138:4 | Definite singular sea | — | [Verse](https://quran.com/7/138) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%287:138:4%29) |
| 7:163:7 | Definite singular sea | — | [Verse](https://quran.com/7/163) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%287:163:7%29) |
| 10:22:6 | Definite singular sea | Yes | [Verse](https://quran.com/10/22) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2810:22:6%29) |
| 10:90:4 | Definite singular sea | — | [Verse](https://quran.com/10/90) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2810:90:4%29) |
| 14:32:21 | Definite singular sea | — | [Verse](https://quran.com/14/32) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2814:32:21%29) |
| 16:14:4 | Definite singular sea | — | [Verse](https://quran.com/16/14) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2816:14:4%29) |
| 17:66:7 | Definite singular sea | — | [Verse](https://quran.com/17/66) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:66:7%29) |
| 17:67:5 | Definite singular sea | — | [Verse](https://quran.com/17/67) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:67:5%29) |
| 17:70:8 | Definite singular sea | Yes | [Verse](https://quran.com/17/70) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2817:70:8%29) |
| 18:61:10 | Definite singular sea | — | [Verse](https://quran.com/18/61) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:61:10%29) |
| 18:63:19 | Definite singular sea | — | [Verse](https://quran.com/18/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:63:19%29) |
| 18:79:7 | Definite singular sea | — | [Verse](https://quran.com/18/79) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:79:7%29) |
| 18:109:4 | Definite singular sea | — | [Verse](https://quran.com/18/109) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:109:4%29) |
| 18:109:9 | Definite singular sea | — | [Verse](https://quran.com/18/109) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:109:9%29) |
| 20:77:12 | Definite singular sea | — | [Verse](https://quran.com/20/77) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2820:77:12%29) |
| 22:65:13 | Definite singular sea | — | [Verse](https://quran.com/22/65) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2822:65:13%29) |
| 26:63:7 | Definite singular sea | — | [Verse](https://quran.com/26/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2826:63:7%29) |
| 27:63:6 | Definite singular sea | Yes | [Verse](https://quran.com/27/63) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2827:63:6%29) |
| 30:41:5 | Definite singular sea | Yes | [Verse](https://quran.com/30/41) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2830:41:5%29) |
| 31:27:8 | Definite singular sea | Yes | [Verse](https://quran.com/31/27) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2831:27:8%29) |
| 31:31:7 | Definite singular sea | — | [Verse](https://quran.com/31/31) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2831:31:7%29) |
| 42:32:5 | Definite singular sea | — | [Verse](https://quran.com/42/32) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2842:32:5%29) |
| 44:24:2 | Definite singular sea | — | [Verse](https://quran.com/44/24) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2844:24:2%29) |
| 45:12:5 | Definite singular sea | — | [Verse](https://quran.com/45/12) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2845:12:5%29) |
| 52:6:1 | Definite singular sea | Yes | [Verse](https://quran.com/52/6) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2852:6:1%29) |
| 55:24:5 | Definite singular sea | — | [Verse](https://quran.com/55/24) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2855:24:5%29) |

#### Additional forms in the alternate counts (10 tokens)

The dry-path expression contributes one token. The indefinite singular, dual, and plural forms of baḥr contribute nine.

| Reference | Use or grammatical form | Attached wāw | Sources |
|---|---|---|---|
| 18:60:10 | Dual | — | [Verse](https://quran.com/18/60) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2818:60:10%29) |
| 20:77:13 | Dry, describing the path | — | [Verse](https://quran.com/20/77) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2820:77:13%29) |
| 24:40:4 | Indefinite singular sea | — | [Verse](https://quran.com/24/40) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2824:40:4%29) |
| 25:53:4 | Dual | — | [Verse](https://quran.com/25/53) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2825:53:4%29) |
| 27:61:13 | Dual | — | [Verse](https://quran.com/27/61) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2827:61:13%29) |
| 31:27:13 | Plural | — | [Verse](https://quran.com/31/27) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2831:27:13%29) |
| 35:12:3 | Dual | — | [Verse](https://quran.com/35/12) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2835:12:3%29) |
| 55:19:2 | Dual | — | [Verse](https://quran.com/55/19) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2855:19:2%29) |
| 81:6:2 | Plural | — | [Verse](https://quran.com/81/6) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2881:6:2%29) |
| 82:3:2 | Plural | — | [Verse](https://quran.com/82/3) · [Corpus word](https://corpus.quran.com/wordmorphology.jsp?location=%2882:3:2%29) |
