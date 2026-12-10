# Numerical Miracles of Quran source inventory

This inventory covers the publisher’s three article files and the two detailed numerical pages in its public website source. It links to the earlier verifiers for claims already in the collection. The live domain and sitemap returned HTTP 403 from the cloud. The public site source references a homepage article component whose file is absent, so this inventory is complete for the five accessible documents and may omit material published only on the live site. [Live site](https://numericalmiraclesofquran.com) · [Pinned article repository](https://github.com/M-Usman10/numerical-miracles-of-quran-articles/tree/206a79b2ceac23776d5404c351db780a1aad89fb) · [Pinned website source](https://github.com/M-Usman10/vercelnumericalmiraclesofquran/tree/8f4902f86dcc5e93ea8a42027f38d3341b56b499)

| Accessible source | Claim coverage |
|---|---|
| *Balanced at the Center* | The midpoint and the 143 equal-frequency word-type claim. [Existing audit 16](../16-al-baqarah-midpoint/README.md) |
| *A Mathematical Harmony in Surah An-Nahl* | The bee lemma, chapter and verse counts, word position 884, letter totals, final-verse arithmetic, chapter and prefix multiples, and the expression for Abjad 4,104. The honeybee chromosome comparison is cited in that note. [Existing audit 17](../17-an-nahl-and-sixteen/README.md) |
| *Surah Al-Fatiha: Divine Precision in Numbers* | All 11 numbered calculations and spelling sensitivity. [Existing audit 18](../18-al-fatiha-and-nineteen/README.md) |
| An-Naḥl website page | Earlier claims from audit 17 plus rukūʿ sections, longest and shortest verses, absent alphabet letters, prime ranks, plant-name calculations in 16:11, and the verse selections by Abjad and word-count divisibility. [Pinned page](https://github.com/M-Usman10/vercelnumericalmiraclesofquran/blob/8f4902f86dcc5e93ea8a42027f38d3341b56b499/app/surah-an-nahl/page.tsx) |
| Ṭā Hā website page | Earlier counts from audit 28 plus the titled-chapter group, Arabic alphabet position and the per-verse maximum. The page’s revelation chronology and interpretive questions are context. [Existing audit 28](../28-central-letter-ta/README.md) · [Pinned page](https://github.com/M-Usman10/vercelnumericalmiraclesofquran/blob/8f4902f86dcc5e93ea8a42027f38d3341b56b499/app/ta-balance/page.tsx) |

## Additional website checks

The table below records the baseline mapping. A later recheck retained hamza printed on a connecting stroke and assigned seated hamza the value 1. On Tanzil Uthmani 1.0.2 it reproduced the website’s six exact Abjad values and verse locations, the 87 words, and the 28,432 sum. [Recheck and per-verse scores](../72-publisher-claim-recheck/README.md#an-naḥl-and-the-six-abjad-verses)

| Claim family | Observed |
|---|---|
| Ṭāʾ titles, openings and verse maximum | Seven Tanzil chapter names contain ط and four Corpus-tagged openings start with it. The first chapter in both lists is 20. Their product is 28, also the chapter 20 count. In conventional Arabic alphabet order, ط is 16th. Four is the per-verse maximum at 5:5, 5:6, 24:21 and 24:26 in both Tanzil editions. |
| An-Naḥl sections and verse extremes | Tanzil lists 16 rukūʿ sections. Verse 16 has the fewest words and lacks 16 of the 28 alphabet letters under carrier folding. Verse 117 has the fewest base letters. Verse 92 has the most base letters in both editions, with 128 in Uthmani and 131 in Simple Plain. Verses 35 and 92 tie at 32 words. The 16 rukūʿ count refers to section metadata. |
| Bee verses 68–69 | Both editions give 37 words. Appending the number 69 gives 3769. The two other 3,769 counts on the page are measured separately in audit 17. |
| Plant names at 16:11 | The digit sum of the Eastern Abjad score plus the letter count gives 16 for all five selected Uthmani forms after removing an attached conjunction where present. Two labels on the cards use other spellings. Printed النخل gives 14, and printed الأعناب gives 18. The Uthmani verse forms are النخيل and الأعنب. Simple Plain gives 16 for three of the five. |
| Prime and alphabet ranks | 11 and 103 are primes 5 and 27 and sum to 114. Five verses have exactly 16 words, with 11 and 103 as the first and last. In عسل, the alphabet positions 18, 12 and 23 sum to 53, the 16th prime. |
| Abjad divisible by 16 | Uthmani gives six verses with a different list and 74 words. Simple Plain gives nine verses and 92 words. The sums are 25,248 and 30,688. Across 162 alternate Abjad rules per edition, at most five of the six exact published verse values agree under a single rule. |
| Word count divisible by 16 | Both editions give the seven listed verses, whose verse numbers sum to 441. Adding 7 gives 448. Adding the observed words in the separate Abjad-divisible selection gives 515 in Uthmani and 533 in Simple Plain. The page reports 528. |

The Abjad sensitivity grid selects one mapping for each of ى, ة, ؤ, ئ and ء and applies it consistently across all of chapter 16. The options use the collection’s usual values, other carrier or letter values, or omit that form. The output records every rule, including those that reproduce none of the targets. [Full results](results.md) · [All alternate Abjad rules](abjad-sensitivity.tsv) · [Related spelling conventions](../61-orthography-and-letter-counts/README.md)

Run `python3 verify.py`. Sources are the shared Arabic text and morphology snapshots and a byte-for-byte copy of Tanzil Quran metadata v1.0 from the pinned mirror. The metadata credits Tanzil.info and gives its license as CC BY. The verifier checks its SHA-256 and counts actual section-start records. [Arabic and Corpus source records](../01-land-and-sea/sources/README.md) · [Bundled metadata](sources/tanzil-quran-metadata.xml) · [Pinned metadata mirror](https://github.com/myquranapp/quran-data/blob/890c49cd61a3684b4bdebba0b62b2eed78811831/quran-data.xml) · [Tanzil metadata project](https://tanzil.net/docs/quran_metadata)

The An-Naḥl and Ṭā Hā observations also motivated two new full-text comparisons. [Chapter multiples and letter centers](../71-chapter-multiples-and-letter-centers/README.md)
