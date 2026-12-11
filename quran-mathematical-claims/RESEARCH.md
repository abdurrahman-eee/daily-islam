# Internet research and scope

GitHub repository search and pinned Git checkouts supplied the online claim inventories. The Python checks use the bundled Tanzil Arabic editions and Quranic Arabic Corpus v0.4. Published readings are treated as claims, and any independent comparator such as a scientific constant is cited separately. The scripts run offline.

| Online source | Claims brought into the comparative audit |
|---|---|
| Ebad ur Rehman's *Quran Scientific & Numerical Explanations* | Qul and qālū, Iblīs and refuge, verse-count indexing by primes, and the Al-Raḥmān prime sum. [Pinned repository](https://github.com/Ebad-urRehman/quran-scientific-numerical-explanations/tree/841d2287d514d022c2f83778c0e9f1da6a346a4d/app_pages/numerical) |
| Cies Breijs's *Analysis of the Qur'an* | Curated integers and fractions, earlier Code 19 rules, the ranking of the final word of 82:19, and one-word Abjad. [Pinned claim list](https://github.com/cies/quran-analysis/blob/9c48897c5fd045cbc5140db4e9761dbb77ce991a/replicate_claims.rb) |
| *Why Quran Is Miracle* | Published rules for lexical pairs, the Hijri count, verse-gap and scientific comparisons, chapter-number patterns, and the 6,236 digit rule. Its chapter-symmetry notes cite *Simetrik Kitap: Kur'an*. [Pinned claim library](https://github.com/ysirblack/why-quran-is-miracle/tree/949160de87b8810f73cd94ac4e8ec8b091f7e46f/miracles) |
| Reproducible numerical-pattern notebooks and Amin Lessan discussion summary | Earlier checks on initials, chapter parity, the middle word of Al-Ikhlāṣ, As-Sajdah, ṭāʾ, and other small-chapter counts. [Pinned notebooks](https://github.com/aboutraza024/NUMERICAL-MIRACLES-OF-QURAN-VERIFICATION-NOTEBOOKS/tree/79021f39370122610b66ccc23eebfa82edb499b0) · [Pinned discussion summary](https://github.com/pizofreude/math-miracle-quran-01/blob/e92092f941ef2e8b03cd50de505fba4674bf1398/README.md) |
| M-Usman10’s *Numerical Miracles of Quran* | Three articles and two detailed pages from the public site source, plus two new full-text comparisons motivated by the An-Naḥl and Ṭā Hā examples. [Source inventory](70-numerical-miracles-site-claims/README.md) · [Whole-text checks](71-chapter-multiples-and-letter-centers/README.md) |
| Al-Qadr in the commentaries of Ibn ʿAṭiyya, Al-Rāzī and Al-Qurṭubī | Published observations about the 27th written word and the three nine-letter phrases. The note links to the original Arabic passages and a modern online retelling. [Claim sources and results](80-al-qadr-and-twenty-seven/README.md) |
| Said Nursi's Letter 29 and Barla letters, with the Hayrat Hüsrev scan | The published divine-name page ratios, numerical counts and a measured example of red-ink alignment on an original page scan. [Source passages, scan and results](83-published-tawafuq-page-claims/README.md) |

## Sources added for the grammar follow-up

- The attributed v0.5 Corpus mirror provides a second word-coordinate export. The verifier documents records that have different syntax fields or missing segment markers. [Corpus comparison](64-corpus-annotation-cross-check/README.md)
- The Corpus maintainer's pinned dependency graphs support direct syntax checks on covered phrases. The graph projection records coverage and direct relation labels at the tested word positions. [Treebank comparison](65-syntax-and-phrase-boundaries/README.md)
- Qur’anpedia mushaf snapshots from Qur’an JSON provide native verse numbering and cross-references for selected readings of the same passages. [Recitation snapshots and dump versions](67-recitations-and-verse-numbering/README.md)

## Claims found that require further evidence

These items are retained here as source leads. They are outside the computed outcome totals.

| Candidate | What remains to test |
|---|---|
| Gulf of Gdańsk as a location encoded by 55:19–20 | An external geographic dataset, a specified coordinate precision and a rule identifying this location among places with a halocline. [Source](https://github.com/ysirblack/why-quran-is-miracle/tree/949160de87b8810f73cd94ac4e8ec8b091f7e46f/miracles/06_verse_gap_alignments/baltic_sea_coordinates) |
| Lightning at 13:13 and Quran 13:13 | An independent record for the reported incident and a defined rule for matching historical events to chapter and verse numbers. [Source](https://github.com/ysirblack/why-quran-is-miracle/tree/949160de87b8810f73cd94ac4e8ec8b091f7e46f/miracles/19_lightning_incident) |
| Recursive letter expansion predicts thematic boundaries in Qāf | Predetermined, independently annotated thematic boundaries and a rule for comparing them with the tree. The published code can generate groups, while matching the themes requires further evidence. [Source](https://github.com/jasonincanada/quran-analysis/blob/6e6886ce33e52228840e8b0fc880925a810a4f0f/Separated%20Letter%20Recursion.md) |
| Probability estimates that combine several observed patterns | A defined set of hypotheses, a defensible null model, and evidence of how counting rules and comparisons were selected. The computed count ledger describes each rule separately. [Source](https://github.com/ysirblack/why-quran-is-miracle/blob/949160de87b8810f73cd94ac4e8ec8b091f7e46f/docs/v2/02_Part2_Mathematical_Structure.md) |

[Combined check ledger](catalog.tsv) · [Numbered index](README.md) · [Arabic source records](01-land-and-sea/sources/README.md)
