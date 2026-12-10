# Two grammatical reversals in Quran 3:27

Quran 3:27 is the only verse in this corpus-wide test with **two consecutive eight-word reversals**. The first exchanges **night** and **day**. The second exchanges **the living** and **the dead**. The two blocks occupy words **1–8** and **9–16**. A separate spelling search found the same positions across all 11 text snapshots tested. [Quran 3:27](https://quran.com/3/27) · [Corpus word-by-word](https://corpus.quran.com/wordbyword.jsp?chapter=3&verse=27)

| Words | Arabic from the Tanzil Uthmani text | Object | After the preposition |
|---:|---|---|---|
| 1–4 | تُولِجُ ٱلَّيْلَ فِى ٱلنَّهَارِ | night | into day |
| 5–8 | وَتُولِجُ ٱلنَّهَارَ فِى ٱلَّيْلِ | day | into night |
| 9–12 | وَتُخْرِجُ ٱلْحَىَّ مِنَ ٱلْمَيِّتِ | the living | from the dead |
| 13–16 | وَتُخْرِجُ ٱلْمَيِّتَ مِنَ ٱلْحَىِّ | the dead | from the living |

## The mathematical rule

Write a four-word clause as `(V, A, P, B)`, with finite verb `V`, direct-object noun `A`, preposition `P`, and its noun complement `B`. The reversal is `(V, B, P, A)`. Applying the reversal twice returns the original clause. The noun order is **A B B A** across the pair. In 3:27 the second pair uses a different verb, preposition and pair of nouns, giving **A B B A · C D D C** across four clauses.

Each slot preserves its grammatical function as the nouns exchange positions. A noun tagged accusative (`ACC`) as the object becomes genitive (`GEN`) as the complement, and the other noun makes the opposite change. The four noun positions have the case pattern **ACC · GEN · ACC · GEN**. The Quranic Arabic Corpus treebank shows each verb's `obj` link and each preposition's `gen` link in the four clauses. A pause sign appears after word 8 in Tanzil Uthmani 1.1. The test counts adjacent word positions, so a standalone pause sign adds no word. [Quranic Arabic Corpus syntax for 3:27](https://corpus.quran.com/treebank.jsp?chapter=3&verse=27) · [Treebank source snapshot](https://github.com/kaisdukes/quranic-corpus-api/blob/17a9062416eccc332111ef3e84f74072d709e187/src/main/resources/data/syntax.txt)

## What the full-text searches found

- **Morphology.** The verifier examined 39,219 within-verse windows of eight consecutive Corpus words. Ten had two finite verb–object–preposition–complement clauses joined by attached *wāw*, with accusative objects and genitive complements. Nine used the same verb lemma and preposition in both clauses. **All nine** exchanged the two noun lemmas, across **eight verses**. The tenth window begins at 3:27:5. It straddles the two reversals and switches both verb and preposition. [Computed results](results.md) · [Frame coordinates and cases](corpus-frames.tsv)
- **Whole written text.** The second checker uses no lemma, part-of-speech tag, list of target nouns, or preposition list. It removes marks for matching, normalizes common alif and yāʾ variants, compares whole words, and allows an attached *wāw* on the repeated head. All **11 snapshots** returned the same nine aligned matches, with the consecutive pair at **3:27**. A separate test of the written final vowels agreed with the four noun-case slots in every match. [Written words and native verse mappings](written-frames.tsv)
- **Alternate rules.** Allowing words between the two clauses in the same verse gives the same nine strict matches. Making *wāw* optional in the written-text search adds no matches. Allowing the second predicate to be an active participle of the same root adds **6:95:6**. There the second head is **مُخْرِجُ**, “bringer forth,” and the following noun is genitive. The only consecutive double remains **3:27**. [Quran 6:95](https://quran.com/6/95) · [Additional word evidence](occurrences.tsv)

The six night/day frames occur at **3:27, 22:61, 31:29, 35:13, 39:5 and 57:6**. The three strict living/dead frames occur at **3:27, 10:31 and 30:19**. Counting frames gives nine. Counting distinct verses gives eight because 3:27 contributes to both groups. [Chapter, verse and word references](corpus-frames.tsv)

## Scope and earlier work

The new result in this collection is the **corpus-wide count and the unique consecutive pair under the stated rule**. The individual reversals in the verse are visible in translations and are discussed in earlier commentary. A published dossier already gives the word-level analysis of 3:27. The public Qurʾanic pattern repositories and verse dossier I could inspect contained related analyses. I found no report of this exact corpus-wide test among those sources. General web and academic search endpoints were unavailable from the cloud, so publication priority remains unconfirmed. This was an exploratory discovery followed by replication across data sources. The result establishes a textual symmetry under the recorded definition. [Published dossier for 3:26–30](https://github.com/Sayyidaladam/nazm-corpus/blob/9fcc8311da859c9a9aa8a74fab368349defcd116/dossiers/dossier-ali-imran-3-26-30.md) · [Earlier public claim collection](https://github.com/ysirblack/why-quran-is-miracle/tree/949160de87b8810f73cd94ac4e8ec8b091f7e46f/miracles) · [Prior ring-composition project](https://github.com/Kennyrogers001/quran-ring-composition/tree/d0f67c6e69213a2633be29ba88593ddfbdf53f09)

## Reproduce it

Run `python3 verify.py` from this folder in the full collection. The inputs include the original Ḥafṣ Corpus, four Tanzil editions, and Qur’anpedia snapshots covering Ḥafṣ, Shuʿbah, Warsh, Qālūn, al-Dūrī and al-Sūsī. The verifier checks the source hashes and uses the native verse numbers and supplied Ḥafṣ mappings in the Qur’anpedia files. Morphological tags come from the Ḥafṣ Corpus. The separately sourced snapshots are used for word-spelling and case-vowel checks.

[Corpus and Tanzil sources](../01-land-and-sea/sources/README.md) · [Additional Uthmani 1.1 source](../60-word-pairs-grammar-and-meaning/README.md) · [Uthmani Minimal source](../61-orthography-and-letter-counts/README.md) · [Qur’anpedia snapshots and versions](../67-recitations-and-verse-numbering/README.md)
