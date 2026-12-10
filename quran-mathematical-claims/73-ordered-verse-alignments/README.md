# The longest ordered alignment of matching Quran verses

**Al-Ḥijr and Ṣād share the longest sequence of identical complete verses in the same order.** An exhaustive comparison of all **6,441 distinct chapter pairs** gives seven matches between chapters 15 and 38. Every other pair gives at most four. The winner and its seven verse pairs held in **all 11 Arabic snapshots**, both with embedded marks retained and with base letters alone. In the Quranic Arabic Corpus, matching each word’s stem lemma and part-of-speech tag extends the alignment to **eight**. [Computed results](results.md) · [All nonzero chapter-pair scores](chapter-pair-scores.tsv)

## The two accounts

Both passages recount the creation of the human, the angels’ prostration and Iblīs’s request for respite. These are the matching slots in the two twelve-verse spans. The complete matches have five intervening slots with different wording. The grammar rule recovers one of those five. [Tanzil verses and native coordinates](winning-alignments.tsv) · [Quran 15:29–40](https://quran.com/15/29-40) · [Quran 38:72–83](https://quran.com/38/72-83)

| Al-Ḥijr | Ṣād in Ḥafṣ numbering | Shared wording or grammatical relation |
|---|---|---|
| 15:29 | 38:72 | The command to prostrate after the human is formed |
| 15:30 | 38:73 | The angels all prostrate |
| 15:34 | 38:77 | The command for Iblīs to leave |
| 15:35 | 38:78 | The six stem lemmas and tags agree. “The curse” and “My curse” have the same noun lemma. |
| 15:36 | 38:79 | Iblīs asks for respite until resurrection |
| 15:37 | 38:80 | The request for respite is granted |
| 15:38 | 38:81 | The term runs until the appointed time |
| 15:40 | 38:83 | The exception for God’s chosen servants |

At 15:35:3 the Corpus splits **ٱللَّعْنَةَ** into an article and the noun. At 38:78:3 it splits **لَعْنَتِىٓ** into the noun and the first-person possessive suffix. Both noun stems carry the lemma `laEonap` and tag `N`. The corpus marks their stem case features as `ACC` and `NOM`, respectively. Requiring all stem features to match brings the maximum back to seven. Comparing lemmas alone also gives eight, with a runner-up of five. [Annotated word evidence](grammar-pair.tsv) · [Corpus 15:35](https://corpus.quran.com/wordbyword.jsp?chapter=15&verse=35) · [Corpus 38:78](https://corpus.quran.com/wordbyword.jsp?chapter=38&verse=78)

## The ranking and the spacing

Each matching verse pair is a point **(x, y)** in a grid of verse numbers. A forward alignment chooses points whose two coordinates both increase, so verses can be skipped and no verse can be reused. The script builds the matching points by indexing complete verse signatures. It then finds a longest path through these points and counts all optimal paths. An independent prefix recurrence verifies the lengths in both directions. Pairs with no shared signature have score zero and are counted in the search total.

The longest path ending at a matching point has length one plus the largest path length among its earlier points, with zero for an empty predecessor set. If several earlier points tie for that maximum, their path counts add. This establishes both the seven-match upper bound and the single optimal coordinate path for the winning chapter pair.

- **Forward order.** Chapters 15 and 38 have exactly one optimal coordinate path. Under the base-letter rule, pairs 7/26, 23/70 and 26/37 reach four. In the stricter written-word comparison the runners-up can vary by snapshot. [Pair scores](chapter-pair-scores.tsv)
- **Fixed spacing.** Every matching cell for 15/38 has the same difference **y − x**. The difference is **+43** in the seven Kūfan-numbered files and **+42** in the Warsh, Qālūn, al-Dūrī and al-Sūsī files. Their native 38:1 combines the two verses numbered 38:1–2 in Ḥafṣ. Their supplied mappings align all seven matches to the same Ḥafṣ coordinates. Scanning all other chapter pairs and all possible differences gives a maximum of four. The added grammatical match has the same **+43** difference in the Corpus. [Alignment coordinates](winning-alignments.tsv)
- **Reverse order.** With increasing **x** and decreasing **y**, the longest exact sequence has two matches. Requiring a true reflection with constant **x + y** lowers the maximum to one. For example, matching 56:74 to 69:52 and 56:80 to 69:43 reverses the order, with gaps of six and nine verses. [Forward and reverse scores](chapter-pair-scores.tsv)

The follow-up on **43** counts every signed offset and checks chapter 43 separately. [Number 43 comparison](../74-number-43-verse-comparisons/README.md)

## Earlier work and reproduction

The HafsOrg *mutashabihat* dataset already lists the seven exact pairs and comparable blocks around them. The new work here is the full-text maximum, the unique optimal path with fixed spacing, the cross-numbering check, and the eight-verse grammar result under the stated rule. Publication priority for these comparative results remains unconfirmed. [Earlier identical verse pairs](https://github.com/HafsOrg/mutashabihat/blob/2f57df49c47d46fc52b459618f8d3204bc5b6b81/data/identical_groups.json#L26-L32) · [Earlier passage comparisons](https://github.com/HafsOrg/mutashabihat/blob/2f57df49c47d46fc52b459618f8d3204bc5b6b81/data/blocks.json#L12-L14)

Run `python3 verify.py` in this folder of the collection. The verifier uses the pinned Arabic inputs and removes only standalone nonletters and any unnumbered chapter-opening Basmala before comparing written words. Base-letter mode also strips nonletter marks and normalizes the written alif waṣlah. The Corpus comparisons retain word boundaries and use the annotated stems in word order. A missing lemma falls back to the full annotated word form. [Python verifier](verify.py) · [Text and Corpus sources](../01-land-and-sea/sources/README.md) · [Recitation snapshots](../67-recitations-and-verse-numbering/README.md)
