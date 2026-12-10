# Claim-by-claim recheck of the publisher’s calculations

The recheck reproduces **143 equal-frequency word types** in Al-Baqarah under a documented heading rule. It also reproduces both **3,769-letter** totals in An-Naḥl and all six values in the website’s **28,432 Abjad** table under a documented spelling rule. The earlier measurements came from different preprocessing choices. The trace records those choices next to the recovered results. [Claim-by-claim trace](claim-trace.tsv) · [Python verifier](verify.py) · [Computed results](results.md)

## Al-Baqarah and the 143 word types

The publisher's Python snippet counts exact whitespace-delimited tokens in a preprocessed verse list. With the same slices and the raw Tanzil files, it gives **156** in Uthmani 1.0.2 and **154** in Simple Plain. Reducing tokens to written base letters gives **143** in both editions if the Basmala embedded at the start of the Tanzil file’s verse 2:1 is retained. Excluding the heading gives **142**. The type that changes is **الرحمن**. Its left count rises from 0 to 1 when the heading is included, matching its right count of 1. [Frequency evidence](baqarah-types.tsv)

QPC Ḥafṣ and Shuʿbah also give **143** using base letters in the numbered verse bodies. The result shown here tests the given slices. In the 286-verse numbering, omitting 2:143 leaves **142** verses on the left and **143** on the right. The equal-sized split is between verses 143 and 144. In the four other numbering snapshots the phrase **أمة وسطا** aligns to native 2:142. [Published Al-Baqarah claim and code](https://github.com/M-Usman10/numerical-miracles-of-quran-articles/blob/206a79b2ceac23776d5404c351db780a1aad89fb/Balanced%20at%20the%20Center%3A%20The%20Design%20of%20Al-Baqarah) · [Earlier baseline audit](../16-al-baqarah-midpoint/README.md)

## An-Naḥl and the 3,769 letters

Tanzil Uthmani 1.0.2 sometimes encodes standalone hamza as **U+0654** on the connecting stroke **U+0640**. The previous base-letter filter discarded the stroke and its marks. The recheck preserves that hamza as **ء** before filtering, including when Unicode places a sukūn before the hamza in the combining sequence.

| Selection | Earlier base count | Recovered hamzas | Recomputed total |
|---|---:|---:|---:|
| Verse 16 across 85 chapters | 3,764 | 5 | **3,769** |
| An-Naḥl 16:1–68 | 3,762 | 7 | **3,769** |

The same rule applied to Simple Plain gives **3,828** and **3,824**. The 16 distinct letters of 16:68 also reproduce when comparing alphabet letters. The raw base forms give 19. Folding alif variants gives 17, and folding **ى** into **ي** gives 16. [Per-verse input counts](nahl-verse-inputs.tsv) · [Published An-Naḥl article](https://github.com/M-Usman10/numerical-miracles-of-quran-articles/blob/206a79b2ceac23776d5404c351db780a1aad89fb/A%20Mathematical%20Harmony%20in%20Surah%20An-Nahl.txt) · [Earlier baseline audit](../17-an-nahl-and-sixteen/README.md)

## An-Naḥl and the six Abjad verses

In addition to retaining the printed hamza, assign **1** to **ؤ** and **ئ** as forms of hamza. This replaces the baseline values of **6** and **10** based on the carriers wāw and yāʾ. Applying the rule to all 128 verses changes both the verse scores and the divisibility selection.

| Verse | Earlier Abjad | Change | Recomputed and published |
|---|---:|---|---:|
| 16:2 | 3,353 | ئ contributes 1 in place of 10 | 3,344 |
| 16:22 | 3,381 | ؤ contributes 1 in place of 6 | 3,376 |
| 16:61 | 7,721 | Two ؤ each contribute 5 less and the recovered ء adds 1 | 7,712 |

The other three listed values also agree. The full recomputation selects exactly **16:2, 17, 19, 22, 61 and 116**. Their **87 words** and **28,432** Abjad sum reproduce, as do **28,432 ÷ 16 = 1,777** and **441 + 87 = 528**. The per-verse trace exposes the two changes individually and together. [All verse scores](nahl-verse-inputs.tsv) · [Published Abjad table](https://github.com/M-Usman10/vercelnumericalmiraclesofquran/blob/8f4902f86dcc5e93ea8a42027f38d3341b56b499/app/surah-an-nahl/page.tsx#L880-L984)

Several other website statements still differ under the tested rules. For example, five verses have exactly 16 written words, while the page names 11 and 103. Those are the first and last. Verse 16 is shortest by words and verse 117 is shortest by base letters. Verse 92 is longest by letters and ties with verse 35 by words. The two plant labels that differ from the Uthmani spellings are tested both ways. [Full claim trace](claim-trace.tsv)

## Al-Fātiḥah, Ṭā Hā and the whole-text checks

The recheck compares each of the **11 Al-Fātiḥah integers** across all **11 text snapshots**, with verse-level letter counts and Abjad scores. Uthmani Minimal reproduces all 11 printed numbers. Point 10’s 274-digit result follows the code’s prefix **17**. Changing only that prefix to **1** gives remainder 15 modulo 19. Following the displayed equation literally and also omitting the final length field gives remainder 12. Point 11 is sensitive to how alif with maddah is counted. [Verse inputs](fatiha-verse-inputs.tsv) · [Published Al-Fātiḥah claims](https://github.com/M-Usman10/numerical-miracles-of-quran-articles/blob/206a79b2ceac23776d5404c351db780a1aad89fb/Surah%20Al-Fatiha%3A%20Divine%20Precision%20in%20Numbers.txt)

The ṭāʾ tally, the four verses at the per-verse maximum, and the **636 + 1 + 636** division all reproduce across the 11 snapshots. In several native numberings 5:6 and 5:7 are the locations aligned to Ḥafṣ 5:5 and 5:6. A separate cumulative-rank calculation confirms the unique initial-letter median. Direct enumeration of individual verse IDs also confirms the An-Naḥl chapter-multiples result and its **119/118** numbering difference. [Published Ṭā Hā page](https://github.com/M-Usman10/vercelnumericalmiraclesofquran/blob/8f4902f86dcc5e93ea8a42027f38d3341b56b499/app/ta-balance/page.tsx) · [Original whole-text audit](../71-chapter-multiples-and-letter-centers/README.md)

## Sources and reproduction

Run `python3 verify.py` with the full collection present. Arabic inputs come from the checksum-verified Tanzil and Qur’anpedia files, and annotations and section starts come from the pinned Corpus and Tanzil metadata. The Al-Fātiḥah comparison targets for points 5–11 are the printed numbers already transcribed in audit 18. The live Abjad-method page and the linked Colab notebooks returned HTTP 403 from this environment. The recheck demonstrates conventions that reproduce the figures. The publisher’s exact input file and preprocessing remain unconfirmed. The honeybee comparison and revelation chronology are historical or scientific context outside the text-counting verifier. [Publisher source inventory](../70-numerical-miracles-site-claims/README.md) · [Original Arabic and Corpus sources](../01-land-and-sea/sources/README.md) · [Recitation and numbering sources](../67-recitations-and-verse-numbering/README.md)
