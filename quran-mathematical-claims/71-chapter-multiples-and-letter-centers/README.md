# Chapter-number multiples and the centers of letters

Two published examples motivated full-text searches. The starting observations are the 119-to-119 count for An-Naḥl and the middle ṭāʾ at the beginning of Ṭā Hā. This audit tests how often the same rules work across the rest of the Quran and across different written sources. [Published examples and coverage](../70-numerical-miracles-site-claims/README.md)

## An-Naḥl is the only chapter with the two matching counts

For each chapter number **n**, take the verses in that chapter numbered **n, 2n, 3n, …** and count their written words. Compare with how many verses from chapter 1 through the end of chapter **n** have a native verse number divisible by **n**. Verse numbering restarts with each chapter. If chapter **j** has **Vⱼ** verses, it supplies exactly **⌊Vⱼ/n⌋** to the second count. A chapter qualifies for the comparison when its own verse **n** exists.

There are **48 eligible chapters** in each source. Only **An-Naḥl** yields equal counts in the seven written snapshots with the same Kūfan boundaries as the Quranic Arabic Corpus. The Corpus word coordinates independently give the same result. Its eight selected verses have **4 + 12 + 17 + 14 + 25 + 15 + 24 + 8 = 119** written words. Through the end of chapter 16 there are **119** verse numbers divisible by 16. The chapter’s Tanzil title, **النحل**, also has Eastern Abjad value **119**. [All 114 chapters per source](chapter-multiples.tsv) · [Earlier chapter-specific result](../17-an-nahl-and-sixteen/README.md)

Warsh, Qālūn, al-Dūrī and al-Sūsī still give **119** written words in the eight selected verses. Their prefix count is **118**. Chapter 4 contributes ten verse numbers divisible by 16 in those files and eleven under the Kūfan boundaries. No eligible chapter has equal counts in these four snapshots. [Source-by-source results](results.md) · [Numbering and snapshot records](../67-recitations-and-verse-numbering/README.md)

## Only ṭāʾ has its middle occurrence inside the disjoint initials

For each observed Arabic letter form, list its occurrences in canonical chapter and native verse order. For an odd count, the sole middle occurrence has the same number before and after it. Compare that position with the opening letters tagged in the Corpus. The verifier reconstructs and checks all **30 tagged tokens** across **29 chapters**, which use **14 distinct initial letters**. It also checks both central positions of letters with even counts.

In every one of the **11 snapshots**, **ط** is the only letter with its median inside the disjoint initials. Its **637th** occurrence is the first letter of **20:1**, with **636** on each side. Neither middle position of an even-count letter falls inside the initials in the tested files. The result holds under both base-letter counting and a second comparison that folds common alif and yāʾ variants and certain hamza carriers. [All letter counts and middle positions](letter-centers.tsv) · [Quran 20:1](https://quran.com/20/1) · [Earlier single-letter audit](../28-central-letter-ta/README.md)

## Reproduce the searches

Run `python3 verify.py` in the numbered folder. The verifier counts space-delimited written words with attached particles. It strips standalone nonletters and unnumbered Basmala headings where present. The Arabic datasets retain native verse boundaries. Letter-position indices count base letters within the verse body. Chapter titles use the attributed Tanzil metadata.

The two full-text comparisons were designed for this project. The published pages already describe the individual 119-to-119 and ṭāʾ midpoint examples. These scans establish the uniqueness and source sensitivity under the stated rules. Publication priority for those comparative results remains unconfirmed. [Computed results](results.md) · [Input sources](../01-land-and-sea/sources/README.md) · [Metadata and website source records](../70-numerical-miracles-site-claims/README.md)
