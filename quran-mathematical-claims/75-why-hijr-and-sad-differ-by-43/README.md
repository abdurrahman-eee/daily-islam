# Why the Al-Ḥijr–Ṣād verse alignment gives 43

The strongest direct relation is **offset = half the verse count of Ṣād − 1**. This holds for the seven exact verse pairs across all 11 snapshots. It also explains why the earlier audit reported two offsets. The seven Kūfan-numbered snapshots give **88 ÷ 2 − 1 = 43**. The other four give **86 ÷ 2 − 1 = 42**. [Computed results](results.md) · [Earlier exact alignments](../73-ordered-verse-alignments/winning-alignments.tsv)

For a matching pair **15:x** and **38:y**, let **H** be half the number of verses in Ṣād. The measured identity is **x − 1 = y − H**. The left side counts verses before the match in Al-Ḥijr. The right side is the matching verse’s position in the second half of Ṣād, with its first verse numbered 1.

| Numbering | First matching Al-Ḥijr verse | First matching Ṣād verse | Verses before the match in Al-Ḥijr | Match position in second half of Ṣād |
|---|---|---|---:|---:|
| Kūfan | 15:29 | 38:72 | 28 | 72 − 44 = 28 |
| Four other snapshots | 15:29 | 38:71 | 28 | 71 − 43 = 28 |

The four other files combine Ḥafṣ 38:1–2 into their native 38:1, before the matching passage. They also combine 38:84–85 into their native 38:83, after the passage. The early combination moves the seven matches one verse earlier. The two combinations together move the midpoint one verse earlier. The chapter 15 positions are unchanged. [Numbering sources](../67-recitations-and-verse-numbering/README.md)

The verifier tested both directions of this rule for every pair of identical complete verses across different chapters. Al-Ḥijr and Ṣād supply seven matches. Every other ordered chapter pair supplies at most one, in all 11 snapshots with both text comparisons. [Every match satisfying the midpoint rule](half-length-offsets.tsv)

## Another relation with Al-Ḥijr’s 99 verses

Before the first exact match there are **28** verses in Al-Ḥijr and **71** in Kūfan Ṣād. Those two counts add to **99**, the number of verses in Al-Ḥijr. Equivalently, the **71** verses from 15:29 through the end of Al-Ḥijr equal the **71** verses before 38:72. For this specific cut convention and canonical chapter order, it is the only exact verse pair satisfying the equality in the seven Kūfan snapshots. The other four give a prefix sum of **28 + 70 = 98**. The evidence table also includes cuts using the other inclusivity conventions and reversed chapter order. [Balanced cuts](balanced-cuts.tsv)

The other counts separate different meanings of the gap. The chapter numbers differ by **23**. In the Tanzil Uthmani 1.0.2 text, the first match is preceded by **219 words** in Al-Ḥijr and **627** in Ṣād, a difference of **408**. The base-letter difference is **1,651**. The **43** total from the previous audit counts equal verses at the same number across the whole Quran. It is a separate count from the offset of this chapter pair. [Earlier number 43 comparison](../74-number-43-verse-comparisons/README.md) · [All source measurements](results.md)

## Checking the scene in the text

Just before the first exact match, **15:28** and **38:71** both begin with the Lord telling the angels that He is creating a human. The Quranic Arabic Corpus gives them the same first **eight word positions** by stem lemma and part of speech. They are the only verses beginning with that eight-word annotated sequence in this Corpus. The following word differs as the passages describe the material. The announcement therefore gives a textual anchor before the first exact verse. [Quran 15:28](https://quran.com/15/28) · [Quran 38:71](https://quran.com/38/71) · [Corpus alignment by verse](corpus-episode-slots.tsv)

The narrative comparison covers **2:30–39, 7:11–27, 15:28–44, 17:61–65, 18:50, 20:115–123 and 38:71–85** in Ḥafṣ coordinates, using the supplied native cross-references. In these selected creation and prostration windows, all seven cross-account exact matches are between Al-Ḥijr and Ṣād. The windows were selected by subject. The midpoint and cut tests independently cover the complete text. [Results in the seven passage windows](creation-account-matches.tsv)

## Reproduce

Run `python3 verify.py` with the full collection present. Each rule uses the same tokenizer and exact verse index as audits 73 and 74. The midpoint and balanced-cut relations were examined after observing the original alignment. Their results establish how the verse positions and boundaries relate in the tested sources. [Arabic text and Corpus sources](../01-land-and-sea/sources/README.md) · [Earlier comparison](../73-ordered-verse-alignments/README.md)

The next study compares the same chapters by letter frequency and shared word sequences. [Letter and word-sequence tests for 43](../76-forty-three-words-and-letters/README.md)
