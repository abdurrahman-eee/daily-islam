# Letter and word-sequence tests for 43

In all **11 Arabic snapshots**, Al-Ḥijr contains **43** written **ج** letters and Ṣād contains **36**. Their difference, **7**, also equals the number of identical complete verses that these two chapters share. This comparison uses written letters and complete verse text. It holds in the snapshots where the earlier verse-number offset is 42 as well as those where it is 43. [Computed results](results.md) · [Letter locations](jim-occurrences.tsv) · [Earlier verse alignment](../73-ordered-verse-alignments/README.md)

The repeated verses occur in both accounts of Adam's creation and Iblīs's refusal to prostrate. [The story, speakers, and differences explained in Bengali](../77-hijr-sad-story-and-speakers/README.md)

## The letter ج

The title **الحجر** contains **ج**. The verifier counts that character in the normalized verse bodies and independently in the raw source strings. Among all 114 chapters, only Al-Ḥijr has exactly **43** occurrences of **ج**, in every snapshot checked. The verifier also tests every chapter pair with a shared complete verse. Only pairs **15/38** and **21/27** have an absolute jīm-count difference equal to their number of matching verse pairs. Their counts of matching pairs are seven and one, respectively. [All chapter counts](chapter-jim-counts.tsv)

The absolute difference in **غ** is also seven, from **8** in Al-Ḥijr and **15** in Ṣād. Some snapshots have further seven-count differences. [All letter counts and differences](hijr-sad-letter-counts.tsv)

## The letter و in the two accounts

The creation and prostration windows defined in the preceding audit are **15:28–44** and **38:71–85** in Ḥafṣ coordinates. Counting base written **و** gives **25** in the first passage and **18** in the second, totaling **43** in every snapshot. The mapped native verses preserve that count. All 21 pairs among the seven previously defined creation passages were checked. Only **15/38** totals 43 for **و**, and other letters also reach 43 in some other passage pairs. [All 21 comparisons per source](creation-account-controls.tsv) · [How the passage windows were defined](../75-why-hijr-and-sad-differ-by-43/README.md)

## Adjacent word sequences

The seven exactly matching verses contain **36 written words** on each side. The number **43** also appears when counting shared sequences of neighboring words in the surrounding alignment.

- In **15:29–40** and **38:72–83**, ten snapshots give **43 occurrences of shared two-word sequences**, allowing a sequence to cross a verse boundary. For example, **سجدين فسجد** uses the last word of one verse and the first of the next in the Uthmani spelling. Counting only within verses gives **35** in those ten snapshots.
- In the slightly larger windows **15:28–40** and **38:71–83**, ten snapshots also give **43 shared three-word sequence occurrences** when verse crossings are allowed. Counting only within verses gives **29**.
- **Tanzil Simple Plain** gives **44** in both searches. In the two-word search, joining its separately written **يا** and **إبليس** into one token changes **44** to **43**, showing the effect of this word boundary.

For each sequence the shared count is the smaller of its two occurrence counts. This is why the two-word result can contain 43 occurrences and 41 distinct sequences. The profile includes single-word counts, both treatments of verse boundaries, the full narrative windows and the full chapters. These tests use overlapping text and were explored after the earlier number 43 observation. [Sequence count profiles](sequence-profile.tsv) · [Matched word sequences and frequencies](shared-sequences.tsv)

Run `python3 verify.py` from the full collection. The letter results use base written characters, with vowel marks and small recitation signs excluded under the collection's existing rules. The underlying Arabic snapshots and verse maps are checked by the shared readers. [Arabic sources](../01-land-and-sea/sources/README.md) · [Recitation snapshots](../67-recitations-and-verse-numbering/README.md)
