# Quran mathematical claims verified with Python

This collection has 83 numbered audits, including full-text studies of mathematical patterns and follow-up studies of grammar, spelling, syntax, recitation sources and statistical sensitivity. The original topics include word-frequency claims, chapter and verse patterns, Code 19, and comparisons with calendar or physical quantities. The catalog covers the claims listed below. There is no fixed inventory of all proposed patterns that can be produced by changing spellings, word boundaries, or arithmetic rules.

Each numbered folder contains a `verify.py`, a claim note with references, and computed results. Word-based audits also retain occurrence tables. In the results, **Matches** means the specified counting rule reproduced the expected value, **Differs** records a discrepancy, and **Comparison** gives a measurement without a proposed target. A computed match establishes the stated numerical observation under that rule. Any inference about intent, chance, or divine origin requires evidence beyond the match.

[বাংলা সারসংক্ষেপ](README.bn.md) · [Grammar and counting guide](GRAMMAR.md) · [Combined check ledger](catalog.tsv) · [Internet research and scope](RESEARCH.md)

## Numbered folders

| No. | Claim note | Main finding |
|---|---|---|
| 01 | [Land and sea](01-land-and-sea/README.md) | 13:32 for selected forms. Twelve of the 13 refer to land. |
| 02 | [Day and days](02-day-and-days/README.md) | 365 singular forms without a possessive suffix. The plural alone gives 27, and adding the dual gives 30. |
| 03 | [Month and months](03-month-and-months/README.md) | 12 singular forms and 21 across grammatical numbers. |
| 04 | [Adam and Jesus](04-adam-and-jesus/README.md) | 25 proper-name tokens each. |
| 05 | [Angels and devils](05-angels-and-devils/README.md) | 88 tokens of each selected lemma. |
| 06 | [World and hereafter](06-world-and-hereafter/README.md) | 115 each under the documented definite-form rules. |
| 07 | [Life and death](07-life-and-death/README.md) | 76 and 50 by noun lemma. None of the tested rules yields 145 each. |
| 08 | [Man and woman](08-man-and-woman/README.md) | 24 each in the grammatical singular. The full noun lemmas give 29 and 26. |
| 09 | [Five prayers](09-five-prayers/README.md) | Five plural forms of the selected lemma across several contexts. |
| 10 | [Summer and winter](10-summer-and-winter/README.md) | One of each in 106:2. |
| 11 | [Basmala word frequencies](11-basmala-word-frequencies/README.md) | The complete Corpus gives 39, 2,699, 57 and 116 under the lemma rules. |
| 12 | [Nineteen and the Basmala](12-nineteen-and-basmala/README.md) | 114 chapters and 114 Basmalas when headings are included. |
| 13 | [Disjoint letters and Qāf](13-disjoint-letters-and-qaf/README.md) | 29 initial-bearing chapters and 57 qāfs each in chapters 42 and 50. Several other letter totals differ by rule or edition. |
| 14 | [Chapter and verse parity](14-chapter-and-verse-parity/README.md) | 57 even and 57 odd chapter-plus-verse-count sums. |
| 15 | [Iron and Abjad](15-iron-and-abjad/README.md) | حديد = 26 and الحديد = 57 by Eastern Abjad. |
| 16 | [Al-Baqarah midpoint](16-al-baqarah-midpoint/README.md) | The midpoint boundary lies between verses 143 and 144. Counting base-letter word types with the file’s opening heading gives 143. |
| 17 | [An-Naḥl and sixteen](17-an-nahl-and-sixteen/README.md) | Several counts reproduce, including 8 words and 32 letters in 16:128. Results for other rules vary. |
| 18 | [Al-Fātiḥah and nineteen](18-al-fatiha-and-nineteen/README.md) | Uthmani Minimal reproduces all 11 article results. The Abjad encodings and letter counts vary across editions. |
| 19 | [Al-Kawthar and ten](19-al-kawthar-and-ten/README.md) | 10 words in both editions. The distinct-letter claims vary by rule. |
| 20 | [Al-Ikhlāṣ at the center](20-al-ikhlas-at-the-center/README.md) | 15 words, 47 letters, and seven words and 22 letters on each side of يلد. |
| 21 | [Cave years, solar and lunar](21-cave-years-solar-and-lunar/README.md) | 300 mean solar years is approximately 309.21 mean lunar years. |
| 22 | [Seven heavens](22-seven-heavens/README.md) | Seven adjacent numeral-and-heavens phrases, allowing either word order. |
| 23 | [Repeated refrains](23-repeated-refrains/README.md) | 31 exact repeats of the refrain in chapter 55 and 10 in chapter 77, counting the reference verse once. |
| 24 | [As-Sajdah and fifteen](24-as-sajdah-and-fifteen/README.md) | Verse 15 contains the prostration word. Its Abjad value depends on the writing and mapping. |
| 25 | [Muhammad and Ahmad](25-muhammad-and-ahmad/README.md) | Four occurrences of Muḥammad and one of Aḥmad. |
| 26 | [Paradise and Hell](26-paradise-and-hell/README.md) | Jahannam occurs 77 times. The tested garden and fire counts differ from 77. |
| 27 | [Believers and disbelievers](27-believers-and-disbelievers/README.md) | The tested masculine plural rules give 179 and 151. |
| 28 | [Central letter ṭāʾ](28-central-letter-ta/README.md) | 1,273 occurrences in both editions. The 637th is the first letter of 20:1. |
| 29 | [Al-ʿAlaq and its first five verses](29-al-alaq-and-first-five-verses/README.md) | Chapter 96 has 19 verses. Both editions have 20 space-delimited words in the opening five. |
| 30 | [An-Naṣr and nineteen](30-an-nasr-and-nineteen/README.md) | 19 words in the chapter and 19 base letters in 110:1. |
| 31 | [Sun and moon](31-sun-and-moon/README.md) | 33 sun and 27 moon lemma tokens. The astronomical comparisons use rounded periods. |
| 32 | [Heat and cold](32-heat-and-cold/README.md) | The selected pairs of lemmas give four each. |
| 33 | [Say and they said](33-say-and-they-said/README.md) | The specified imperative and perfect forms each occur 332 times. |
| 34 | [Iblīs and seeking refuge](34-iblis-and-seeking-refuge/README.md) | Iblīs occurs 11 times, while the specific first-person imperfect verb occurs seven times. |
| 35 | [Golden-ratio comparison](35-chapter-sums-and-golden-ratio/README.md) | 7,906 / 4,885 ≈ 1.618424, close to φ ≈ 1.618034. |
| 36 | [Hijri day counts](36-hijri-day-counts/README.md) | The published exclusions give 354. Masculine plural plus dual gives 29, while all plural tags plus dual give 30. |
| 37 | [Sun temperature and verse gap](37-sun-temperature-verse-gap/README.md) | The exclusive gap is 5,778. The IAU nominal temperature is 5,772 K. |
| 38 | [Silver melting-point gaps](38-silver-melting-point-gap/README.md) | Exclusive gaps of 961 and 962 use two different endpoints. |
| 39 | [Iron melting and boiling gaps](39-iron-melting-and-boiling-gaps/README.md) | The selected inclusive melting gap is 1,538. The exclusive boiling gap is 2,863. |
| 40 | [Gold gaps and atomic number](40-gold-melting-point-and-atomic-number/README.md) | Both selected 1,064 gaps reproduce. The claimed 79 divine-name tokens give 80. |
| 41 | [Apollo 11 and the Hijri year](41-moon-landing-and-hijri-year/README.md) | 1,389 verses follow 54:1. The landing falls in tabular Hijri year 1389. |
| 42 | [Zakāh and blessing](42-zakah-and-blessing/README.md) | The zakāh lemma and tokens from the blessing root each give 32. |
| 43 | [Righteous and wicked](43-righteous-and-wicked/README.md) | 6:3 for the specified written forms. Counting the full fujjār lemma gives four. |
| 44 | [People of Paradise and Fire](44-people-of-paradise-and-fire/README.md) | The distinct-verse rule gives 13:26. The unfiltered adjacent token count gives 14:26. |
| 45 | [Messengers and prophet names](45-messengers-and-prophet-names/README.md) | The 25 selected names total 510. The messenger lemma gives 332. |
| 46 | [Prime verse-count sums](46-prime-verse-count-sums/README.md) | The stated sum gives 6,236 with the documented prime-indexing rule. |
| 47 | [Written integers and fractions](47-written-integers-and-fractions/README.md) | Located anchors for all 30 listed integers and eight listed fractions. The integers sum to 162,146. |
| 48 | [One and the Allah ending](48-one-and-allah-ending/README.md) | The Abjad value of واحد is 19. The final token of 82:19 is the nineteenth Allah lemma from the end. |
| 49 | [Sirius and distance](49-sirius-words-letters-and-radius/README.md) | The selected word gap gives 86. The claimed 861 letters give 858 and 871 in the two editions. |
| 50 | [Ash-Shams endings](50-ash-shams-verse-endings/README.md) | All 15 verses end in ها when common alif variants are unified. |
| 51 | [Clay and carbon](51-clay-and-carbon/README.md) | The clay lemma occurs twelve times. |
| 52 | [Camel day-token gap](52-camel-day-token-gap/README.md) | The source's spelling exclusions give 296. A singular Corpus rule gives 295. |
| 53 | [Day tokens before 2:222](53-day-tokens-before-verse-222/README.md) | The Corpus singular count gives 11. The source's nested substring checks give 15. |
| 54 | [Iron and Earth's inner core](54-iron-and-earth-core-depth/README.md) | 57:25 is numbered verse 5,100. The scientific reference depth is approximate. |
| 55 | [Belief and disbelief ratios](55-belief-and-disbelief-ratios/README.md) | The documented selections of four noun lemmas yield 5:3, 9:8 and 5:4. |
| 56 | [Chapter-position symmetries](56-chapter-position-symmetries/README.md) | The selected parity, divisibility and set comparisons reproduce. |
| 57 | [Verse-total digit pattern](57-verse-total-digit-pattern/README.md) | 6,236 is twelfth of the 23 four-digit numbers meeting the chosen rule. |
| 58 | [Calendar grammar and spelling](58-calendar-grammar-sensitivity/README.md) | Vowel and inflection rules recover the day and month locations in both editions, with a tag discrepancy that changes 29 to 30. |
| 59 | [Land and sea grammar and meaning](59-land-and-sea-grammar-and-senses/README.md) | The geographical count is 12:32. The same case filter gives 12:22, and the exact adjacent coordination gives 7:7. |
| 60 | [Word pairs, forms, and meanings](60-word-pairs-grammar-and-meaning/README.md) | The published 510 messenger substring count admits verbs and participles. The messenger noun lemma gives 332. |
| 61 | [Orthography and letter counts](61-orthography-and-letter-counts/README.md) | Three editions and 2,385 sensitivity rows. The 133 nūn count requires counting the heading and spelling out the initial. |
| 62 | [Structure and statistical sensitivity](62-structure-and-statistical-sensitivity/README.md) | The 57:57 split occurs in approximately 15% of both shuffle models. Verse-gap comparisons vary with endpoint and sense rules. |
| 63 | [Verbs, phrases, and clitics](63-verbs-phrases-and-clitics/README.md) | The selected forms of qul and qālū give 332:332. Excluding attached prefixes gives 293:250. |
| 64 | [Corpus annotation cross-check](64-corpus-annotation-cross-check/README.md) | Twenty-nine rule selections agree at the word-coordinate level across two Corpus exports. Export anomalies are recorded separately. |
| 65 | [Syntax and phrase boundaries](65-syntax-and-phrase-boundaries/README.md) | Direct construct and coordination relations support the covered candidates. The available treebank has explicit word nodes in 2,436 verses. |
| 66 | [Basmala grammar and referents](66-basmala-grammar-and-reference/README.md) | The 19 spelling list excludes بسم. Two explicitly human raḥīm uses account for the difference between 116 and 114. |
| 67 | [Recitations and verse numbering](67-recitations-and-verse-numbering/README.md) | Five additional transmissions and two Ḥafṣ controls. Native numbering and grammatical readings can change headline results. |
| 68 | [Two consecutive grammatical reversals](68-reciprocal-clause-pairs/README.md) | Nine reciprocal clause pairs in eight verses. Only 3:27 has two consecutively, reproduced in 11 source snapshots. |
| 69 | [The longest repeated passage](69-longest-repeated-passage/README.md) | 23:5–8 and 70:29–32 are the unique four-verse repeat and share the longest base-letter match of 28 consecutive words. |
| 70 | [Numerical Miracles of Quran source inventory](70-numerical-miracles-site-claims/README.md) | Three articles and two public website pages. An-Naḥl has 16 rukūʿ sections, and the reported Abjad verse list varies with the mapping. |
| 71 | [Chapter multiples and letter centers](71-chapter-multiples-and-letter-centers/README.md) | An-Naḥl has the only 119-to-119 match in the Kūfan-numbered sources. Ṭāʾ is the only letter with its middle occurrence in the disjoint initials. |
| 72 | [Publisher claim recheck and calculation trace](72-publisher-claim-recheck/README.md) | The exact preprocessing that reproduces Al-Baqarah’s 143 word types, both An-Naḥl letter totals of 3,769, and the An-Naḥl Abjad table. |
| 73 | [Ordered verse alignments](73-ordered-verse-alignments/README.md) | Al-Ḥijr and Ṣād share seven identical verses in order and at one offset. Matching stem lemmas and tags adds an eighth. |
| 74 | [Number 43 and matching verses](74-number-43-verse-comparisons/README.md) | Same-number exact matches total 43 under the Kūfan base-letter rule. The Al-Ḥijr–Ṣād offset moves from +43 to +42 under other boundaries. |
| 75 | [Why Al-Ḥijr and Ṣād differ by 43](75-why-hijr-and-sad-differ-by-43/README.md) | The offset is half of Ṣād’s verse count minus one in all 11 snapshots. The account’s introductory wording also aligns. |
| 76 | [Letter and word-sequence tests for 43](76-forty-three-words-and-letters/README.md) | Written jīm counts are 43 and 36 in Al-Ḥijr and Ṣād. The two selected accounts together contain 43 written wāw letters. |
| 77 | [The story and speakers in Al-Ḥijr and Ṣād](77-hijr-sad-story-and-speakers/README.md) | Eight standalone qāla tokens in each account across 11 Arabic snapshots. The Bengali notes compare the events and the sequence of speakers. |
| 78 | [Narrative openings and endings in Ash-Shuʿarāʾ](78-ash-shuara-narrative-pattern/README.md) | Five consecutive accounts have the same verses in positions three through five and the same closing verse. The full-text scan finds one run of five for a three-verse opening. |
| 79 | [Four question pairs in Al-Wāqiʿah](79-al-waqiah-four-questions/README.md) | The four adjacent pairs at 56:58–72 share the “you or We” contrast. Each finite verb matches the final active participle by root. |
| 80 | [Al-Qadr and twenty-seven](80-al-qadr-and-twenty-seven/README.md) | Of 30 written words, the 27th is **هي**. The nine-letter phrase **ليلة القدر** occurs three times. The audit records the classical sources and counting alternatives. |
| 81 | [Conditional openings in At-Takwīr and Al-Infiṭār](81-takwir-infitar-conditional-structure/README.md) | At-Takwīr opens with the longest run of three-word verses, 13. The next verse and Al-Infiṭār 82:5 are the only occurrences of the shared three-word answer opening. |
| 82 | [Page openings and endings](82-page-opening-and-ending-verses/README.md) | The longest verse, 2:282, is the only complete single-verse page in the 604-page Madani layout. Only two verse texts recur as page endings. |
| 83 | [Published Tawafuq page claims](83-published-tawafuq-page-claims/README.md) | The Hüsrev scan shows three groups of aligned red divine names. The exact ratios 1:1, 1:2 and 1:3 occur in 167 of 462 positive adjacent-page pairs in the Madani map. |

## Reproduce the audit

Run from the collection folder with Python 3.10 or later. The scripts use only the standard library and bundled inputs.

```sh
python3 00-tools/run_all.py
python3 04-adam-and-jesus/verify.py
```

The shared reader checks source SHA-256 digests, validates verse and morphology coverage, and counts each matching word position once per rule. The main corpus contains 114 chapters and uses the 6,236-verse numbering in the two Tanzil editions. Outside chapter 1, the text files embed unnumbered opening Basmalas in most first verses. Structural checks remove those prefixes when counting numbered verse bodies. The Basmala audit counts the headings separately.

For lexical comparisons, a **lemma** is the dictionary entry annotated by the Corpus, a **root** groups related words, and a **standalone spelling** preserves attached letters such as the conjunction wāw. A search strategy can give different results in each representation. Structural checks also state the treatment of diacritics, spelling variants and Abjad values. Each rule is shown beside its result.

[Source files, versions and credits](01-land-and-sea/sources/README.md) · [Checksums](01-land-and-sea/sources/SHA256SUMS) · [Shared Python reader](00-tools/quran.py)
