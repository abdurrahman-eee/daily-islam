# What the number 43 measures in the verse alignment

The number **43** is the difference between two **local verse numbers** in the Kūfan numbering. In the first exact match, **38:72** corresponds to **15:29**, and **72 − 29 = 43**. Counting each account from its first match gives the same seven relative positions in all 11 snapshots: **0, 1, 5, 7, 8, 9, 11**. This preserves the within-account spacing even when the numbering of Ṣād changes. [Previous alignment audit](../73-ordered-verse-alignments/README.md) · [Computed results](results.md)

## What happens when the same search is run for every number

Each exact cross-chapter match is counted once, with the lower-numbered chapter first. Subtract the first verse number from the second and tally every resulting signed offset. Repeat this for base letters and for NFC written words, retaining embedded marks in the latter comparison.

- **+43** is the most frequent nonzero signed offset in the seven Kūfan-numbered files, with exactly **seven pairs**. All are the Al-Ḥijr–Ṣād alignment. The same seven pairs occupy **+42** in the other four files and still lead the nonzero tally. They merge the opening two Ḥafṣ verses of Ṣād into one native verse.
- A separate count gives **43 pairs of identical verses at the same local verse number** across distinct chapters in the seven Kūfan-numbered files under the base-letter rule. These are **21** pairs from seven occurrences of **حم**, **15** from six occurrences of **الم**, **1** from **طسم**, and **6** other pairs. Each count describes pairs of verse locations. For example, seven occurrences of حم yield **7 × 6 ÷ 2 = 21** pairs. The Ḥafṣ Nastaliq file gives **38** with marks retained. The other four numberings give **6** by base letters, with some initials joined to surrounding words rather than numbered separately.
- Counting verses continuously from the start of the Quran gives a gap of **2,211** for each of the original seven pairs in the Kūfan files and **2,199** in the four other files. This comparison uses one-based global verse positions. [All signed offsets](offset-profile.tsv) · [Exact matched verses](selected-matches.tsv)

## Other direct checks on 43

| Test | Result |
|---|---|
| Reverse-signed verse-number difference **−43** | Under Kūfan numbering there is one exact pair, **74:55** and **80:12**, both **فَمَن شَآءَ ذَكَرَهُۥ**. The other native numberings give one or two pairs. |
| A gap of 43 verse positions within the same chapter | Six pairs under Kūfan numbering and four under the other numberings. All are repetitions of the refrain in **Ar-Raḥmān**, chapter 55. |
| Take two chapters whose chapter numbers differ by 43 | One exact verse pair in every snapshot. In Ḥafṣ it is **38:87** and **81:27**, both **إِنْ هُوَ إِلَّا ذِكْرٌ لِّلْعَٰلَمِينَ**. This measures the gap between the chapter numbers, **81 − 38**, separately from the local verse numbers. |
| The chapter numbered 43 | **Az-Zukhruf**, with **89 verses** in all 11 snapshots. It has no complete-verse match with either Al-Ḥijr or Ṣād. Verse 43 exists in 54 chapters. |
| The phrase at **43:43** in Ḥafṣ | It includes the ordered lemmas for **“a straight path,”** as does **15:41**, just after the seven-match passage. The Corpus finds 31 adjacent occurrences of those lemmas and two with one intervening word. The two verses use different constructions. The supplied mappings place Ḥafṣ 43:43 at native 43:42 in the other four files. |
| Elementary arithmetic | **43 is the 14th prime.** |

The new numerical observation is the **43 same-number pairs under a specified counting convention**. The comparison across numberings identifies which parts of the original clue are stable: the seven matching verses and their relative spacing. [Exact matches and native references](selected-matches.tsv) · [Straight-path lemma evidence](straight-path-phrase.tsv) · [Quran 43:43](https://quran.com/43/43) · [Quran 15:41](https://quran.com/15/41)

Run `python3 verify.py` with the full collection present. The verifier checks the same-number count independently by grouping equal verses by their native verse number and adding the number of unordered pairs in each group. Verse signatures use the same tokenizer and heading treatment as audit 73. [Arabic text and Corpus sources](../01-land-and-sea/sources/README.md) · [Recitation and native numbering sources](../67-recitations-and-verse-numbering/README.md) · [Tanzil chapter metadata](../70-numerical-miracles-site-claims/README.md)

The follow-up compares the two chapters directly and shows that the offset is half of Ṣād’s verse count minus one in every tested snapshot. [Direct Al-Ḥijr–Ṣād comparison](../75-why-hijr-and-sad-differ-by-43/README.md)
