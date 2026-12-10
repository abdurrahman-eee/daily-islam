# How Arabic spelling and recitation marks change letter counts

The same verse can have different letter counts when the counting unit changes. This audit applies one rule at a time to three Tanzil editions, checks the mapping of all 30 Corpus-tagged disjoint initial tokens in every edition, and tests the same 15 targets under each convention. The editions represent different orthographic presentations of the same verse-numbering tradition.

| Claim | Recomputed result |
|---|---|
| Basmala has 19 letters | All three editions give 19 written base letters. Counting each shadda as a second instance gives 22. Counting the dagger alif too gives 23. |
| The Al-Fātiḥah verse-length number is divisible by 19 | Prepending the chapter number to the seven base-letter counts gives remainder 0 in Uthmani and Uthmani Minimal, and 7 in Simple Plain. The latter has full-sized alifs in words such as مَالِكِ at 1:4. |
| Al-Kawthar has 10 distinct letters per verse | Folding alif variants gives 10, 10 and 11. Verse 108:3 has more than 10 distinct letters in all 53 tested rules for each edition. Counting each letter exactly once per chapter answers a different question from counting distinct letters per verse. |
| Both qāf chapters contain 57 qāfs | Both chapters give 57 under base-letter counting in all three editions. Doubling marked consonants changes the counting unit and the result. |
| Chapter 68 contains 133 nūns | The numbered verses contain 131 written nūns. Spelling the first initial ن as نون gives 132. Spelling the initial and also counting the unnumbered Basmala gives 133. |
| The seven ḥāʾ–mīm chapters contain 2,147 occurrences of those letters | The numbered verses give 2,112. The seven unnumbered Basmalas contribute 35 more under the same base-letter rule. |
| Chapters 7, 19 and 38 contain 152 ṣāds | Simple Plain gives 152. Both Uthmani editions give 153 written ṣāds, or 152 when the counted letter follows the small sīn at 7:69 instead of the full ṣād in بَصْۜطَةً. |
| Chapter 36 contains 285 yāʾ and sīn letters | The base counts are 219 in both Uthmani editions and 261 in Simple Plain. Folding ى to ي and treating ئ as ي yields 283 and 291 respectively. The tested rules give no total of 285. |

## Counting conventions

The base algorithm uses canonical Unicode composition and retains letters, so combining vowel and pause signs add nothing. It reads ٱ as alif and omits tatweel, a formatting stroke. The reported base calculation agrees with the collection's shared letter reader for every verse in every edition. Examples such as the decomposed maddah in 91:11 explain why a display that ends in هَآ can become هآ after NFC and fail an exact suffix search for ها. Folding the alif forms makes the two sequences comparable for that check. [Quran 91:11](https://quran.com/91/11) · [Unicode Arabic code chart](https://www.unicode.org/charts/PDF/U0600.pdf) · [Unicode normalization](https://www.unicode.org/reports/tr15/)

The grid crosses three carrier policies with four independent switches, producing 48 rules. Carrier policies preserve seated hamza forms, fold alif forms alone, or also fold ؤ into و and ئ into ي. The four switches fold alif maqṣūrah ى into ي, count the consonant marked with shadda twice, count a dagger alif as an extra alif, or count small waw and yāʾ as full letters. For example, identifying ى and ي counts together shapes that can have different grammatical or phonological roles. The matrix applies that choice consistently, including where it breaks a proposed total. [Tanzil text types](https://tanzil.net/docs/quran_text_types) · [Quran 1:1](https://quran.com/1/1) · [Quran 1:4](https://quran.com/1/4) · [Quran 108](https://quran.com/108)

Five further rules test carrierless hamza encoded on tatweel, the small sīn sign, or the choices to include the heading and spell the disjoint initials. For spelling, the verifier replaces each Corpus-tagged initial at its checked position with its Arabic letter name. It also checks that chapters 2–114 have an unnumbered heading except chapter 9, while the opening Basmala remains part of the numbered text at 1:1. These rules model explicit changes to the written count. Actual recitation also involves vowel lengths, assimilation, connected reading and pausing. The normalization switches do not calculate a full phonetic transcription or establish an alternate reading. [Quran 7:69](https://quran.com/7/69) · [Quran 42:1–2](https://quran.com/42/1-2) · [Quran 68:1](https://quran.com/68/1) · [Corpus morphology tagset](https://corpus.quran.com/documentation/tagset.jsp)

The all-rule match counts describe sensitivity to these specific choices. They have no sampling interpretation, since the normalizers act on the same words, often change the same code points, and produce correlated counts. [Code 19 claim collection](https://www.masjidtucson.org/quran/appendices/appendix1.html) · [Original Al-Fātiḥah checks](../18-al-fatiha-and-nineteen/README.md) · [Original Al-Kawthar checks](../19-al-kawthar-and-ten/README.md) · [Original initial-letter checks](../13-disjoint-letters-and-qaf/README.md)

## Reproduce the audit

Run `python3 -B verify.py`. The verifier checks the source digests and verse IDs before computing results. [Reported comparisons](results.md) · [All 2,385 edition-policy-target results](sensitivity.tsv) · [Selected word-by-word Unicode evidence](orthography-evidence.tsv)

- The two existing editions and the Quranic Arabic Corpus v0.4 remain in the shared source folder. [Existing source records](../01-land-and-sea/sources/README.md)
- **Tanzil Quran Text, Uthmani Minimal v1.1** is the exact Git blob retrieved as `quran-uthmani-min.txt` from the pinned mirror revision. Its embedded Tanzil copyright and license notice remains intact. SHA-256 `b58872d2c299d718b49098605749f79d3463bfa8989e8045fb15aff5fd3a645c`. [Bundled Uthmani Minimal text](sources/quran-uthmani-minimal-1.1.txt) · [Pinned mirror](https://github.com/Aizen-Sasuke/quran-in-numbers/blob/04874957022269c5dc1b0e15ffb0ce66e0eb12a3/quran-uthmani-min.txt) · [Tanzil Project](https://tanzil.net/download/) · [Tanzil text license](https://tanzil.net/docs/text_license)
