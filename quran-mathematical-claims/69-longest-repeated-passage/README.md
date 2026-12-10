# The Quran’s longest repeated passage

**Quran 23:5–8 and 70:29–32 form the only repeated sequence of four consecutive complete verses in the full-text scan.** The two passages also contain the longest continuous match by written words. The four verses share 26 words, and the first two words of the following verse match as well, giving **28 words** when comparing base letters. The same locations and lengths appeared in all 11 Arabic text snapshots checked. [Computed results](results.md) · [Al-Muʾminūn 23:5–9](https://quran.com/23/5-9) · [Al-Maʿārij 70:29–33](https://quran.com/70/29-33)

| Al-Muʾminūn | Al-Maʿārij | Shared Arabic in Tanzil Uthmani 1.1 | Words |
|---|---|---|---:|
| 23:5 | 70:29 | وَٱلَّذِينَ هُمْ لِفُرُوجِهِمْ حَٰفِظُونَ | 4 |
| 23:6 | 70:30 | إِلَّا عَلَىٰٓ أَزْوَٰجِهِمْ أَوْ مَا مَلَكَتْ أَيْمَٰنُهُمْ فَإِنَّهُمْ غَيْرُ مَلُومِينَ | 10 |
| 23:7 | 70:31 | فَمَنِ ٱبْتَغَىٰ وَرَآءَ ذَٰلِكَ فَأُو۟لَٰٓئِكَ هُمُ ٱلْعَادُونَ | 7 |
| 23:8 | 70:32 | وَٱلَّذِينَ هُمْ لِأَمَٰنَٰتِهِمْ وَعَهْدِهِمْ رَٰعُونَ | 5 |
| 23:9, words 1–2 | 70:33, words 1–2 | والذين هم, shown without marks | 2 |

Both passages describe qualities such as guarding chastity and keeping trusts and covenants. The 29th word in the alignment differs. At 23:9 it is **عَلَىٰ**, as the verse turns to prayer. At 70:33 it is **بِشَهَٰدَٰتِهِمْ**, as the verse turns to testimony. [Matched Arabic with surrounding words](longest-matches.tsv)

## How Python established the maximum

The verifier starts at every eligible verse or word position, groups exactly equal sequences, and extends each repeated group one unit at a time. Positions may overlap. If a sequence of length `k` occurs at two positions, its first `k − 1` units must also match at those positions. So the first length with no matches rules out every longer repeat.

- **Complete verses.** The scanner compares tuples of whole verse texts using each source’s native verse boundaries. One four-verse sequence occurs twice. Zero five-verse sequences repeat. Joining chapters into one stream gives the same maximum.
- **Consecutive written words.** The scanner also joins the words across verse breaks. One 28-word sequence occurs twice. Zero 29-word sequences repeat. For lengths 25, 26, 27 and 28, the counts of matching pairs are **4, 3, 2 and 1**. The 28-word pair already supplies all of those smaller matches. The longest match elsewhere is 24 words. In Tanzil Uthmani 1.0.2 it runs from 4:43 word 20 through word 43, and from 5:6 word 22 through word 45. [Counts at every checked length](scan-summary.tsv) · [Quran 4:43](https://quran.com/4/43) · [Quran 5:6](https://quran.com/5/6)

The base-letter test splits at whitespace, excludes standalone marks and unnumbered chapter-opening Basmalas, retains 1:1, and treats alif waṣlah as alif. Attached particles remain part of their written word. Native verse counts range from 6,214 to 6,236 across the files, and the winner has the same verse numbers in every file. The evidence includes both native verse numbers and the supplied Ḥafṣ mappings. [Source-by-source counts](scan-summary.tsv) · [Coordinates and Ḥafṣ mappings](longest-matches.tsv)

## Spelling and grammar checks

Keeping the full NFC-normalized written words, including attached marks, still gives the same four-verse maximum in all 11 snapshots. The longest word match remains 28 in three snapshots and stops at 27 in eight. In the eight files, the final **هُم** carries a sukūn mark in 23:9 and omits it in 70:33. The base spelling is identical. [Written forms by source](longest-matches.tsv)

The separate Quranic Arabic Corpus v0.4 scan agrees on the 28-word maximum and the 24-word next length after stripping Buckwalter vowel marks, shadda and superscript alif and equating its two alif-waṣlah/ordinary-alif symbols. Raw Buckwalter differs at word 28 (`humo` and `hum`). The Corpus assigns different tags at two earlier aligned positions. **إِلَّا** is tagged `RES` and `EXP`, and **فَمَنِ** has `REL` and `COND` stem tags. These tag differences appear at identical written forms. [Corpus word alignment](corpus-alignment.tsv) · [Corpus tagset](https://corpus.quran.com/documentation/tagset.jsp)

## Earlier work and scope

The HafsOrg *mutashabihat* dataset already records the four matched verse pairs and a 28-word run when it compares these passages. The result contributed here is the exhaustive check that these are the unique maxima across the full text, the gap down to the next independent match, and the replication across recitation and spelling sources. I found no report of that combined result in the sources I could inspect. General web search was unavailable from the cloud, so publication priority remains unconfirmed. The counts establish a pattern in the specified text data. A claim of divine origin requires a separate argument. [Earlier verse matches](https://github.com/HafsOrg/mutashabihat/blob/2f57df49c47d46fc52b459618f8d3204bc5b6b81/data/identical_groups.json#L41-L44) · [Earlier 28-word comparison](https://github.com/HafsOrg/mutashabihat/blob/2f57df49c47d46fc52b459618f8d3204bc5b6b81/data/blocks.json#L25) · [Curated parallel-verses notes](https://github.com/srmdn/quran-mutashabihat/blob/302717e8602ac5b3905918f87d2675af2a08f883/pairs.json#L8102-L8113)

## Reproduce it

Run `python3 verify.py` from this folder in the full collection. The verifier checks the pinned input hashes and runs offline. Four text snapshots come from Tanzil and seven come from Qur’anpedia, together representing Ḥafṣ, Shuʿbah, Warsh, Qālūn, al-Dūrī and al-Sūsī. The Quranic Arabic Corpus supplies a separate annotated dataset in the Ḥafṣ tradition. [Python verifier](verify.py) · [Original Arabic and Corpus sources](../01-land-and-sea/sources/README.md) · [Additional Tanzil Uthmani source](../60-word-pairs-grammar-and-meaning/README.md) · [Tanzil Uthmani Minimal source](../61-orthography-and-letter-counts/README.md) · [Qur’anpedia snapshots and versions](../67-recitations-and-verse-numbering/README.md)
