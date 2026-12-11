# Daily Islam

This repository contains Python audits of numerical and grammatical claims about the Quran. Each numbered audit preserves its counting rules, source references, computed results, and supporting evidence.

## Browse the results

| Start here | What it contains |
|---|---|
| [Numbered audit index](quran-mathematical-claims/README.md#numbered-folders) | All 83 numbered audits, with a summary and links to each folder |
| [Combined results catalog](quran-mathematical-claims/catalog.tsv) | 4,108 checks with expected values, observed values, outcomes, and report paths |
| [Grammar and counting guide](quran-mathematical-claims/GRAMMAR.md) | How morphology, spelling, syntax, recitation, and counting conventions affect the results |
| [বাংলা সারসংক্ষেপ](quran-mathematical-claims/README.bn.md) | A Bengali summary of selected findings |
| [Original land-and-sea audit](quran-land-sea/README.md) | The original claim, counted occurrences, and source references |
| [Reciprocal clause audit](quran-mathematical-claims/68-reciprocal-clause-pairs/README.md) | The whole-text search for the double grammatical reversal in Quran 3:27 |
| [Longest repeated passage audit](quran-mathematical-claims/69-longest-repeated-passage/README.md) | The unique four-verse and 28-word repeat in Quran 23 and 70 |
| [Numerical Miracles of Quran source inventory](quran-mathematical-claims/70-numerical-miracles-site-claims/README.md) | Three articles and two public website pages, with claim-by-claim results and links |
| [Publisher claim recheck](quran-mathematical-claims/72-publisher-claim-recheck/README.md) | Step-by-step reproduction of the Al-Baqarah word count and An-Naḥl letter and Abjad totals |
| [Ordered verse alignments](quran-mathematical-claims/73-ordered-verse-alignments/README.md) | The seven exact and eight grammatical verse matches between Al-Ḥijr and Ṣād |
| [হিজর ও সাদে আদম–ইবলিসের ঘটনা](quran-mathematical-claims/77-hijr-sad-story-and-speakers/README.md) | Bengali verse-by-verse comparison and a Python audit of the Arabic speech markers |
| [The narrative structure of Ash-Shuʿarāʾ](quran-mathematical-claims/78-ash-shuara-narrative-pattern/README.md) | A whole-Quran comparison of repeated, consecutive verse openings between recurring endings |
| [Four question pairs in Al-Wāqiʿah](quran-mathematical-claims/79-al-waqiah-four-questions/README.md) | A whole-Quran search for the question frame and a check of the four matching verb and participle roots |
| [Al-Qadr and twenty-seven](quran-mathematical-claims/80-al-qadr-and-twenty-seven/README.md) | Classical sources and a Python check of the 27th word and three nine-letter phrases |
| [The conditional openings of At-Takwīr and Al-Infiṭār](quran-mathematical-claims/81-takwir-infitar-conditional-structure/README.md) | Thirteen consecutive three-word verses, a shared answer opening, and a whole-Quran grammar comparison |
| [Page openings and endings](quran-mathematical-claims/82-page-opening-and-ending-verses/README.md) | Page 48's single verse, repeated page-ending verses, and shared phrases at both page edges |
| [Published Tawafuq page claims](quran-mathematical-claims/83-published-tawafuq-page-claims/README.md) | Nursi's original claims, measurements from the Hüsrev scan, and a full Madani page-ratio check |

## Reproduce the results

Run from the repository root with Python 3.10 or later. The audit scripts use the standard library and bundled inputs.

```sh
python3 quran-mathematical-claims/00-tools/run_all.py
```

To run a single audit, use its `verify.py`. Source versions, credits, and checksums are recorded alongside the data. [Arabic text and Corpus sources](quran-mathematical-claims/01-land-and-sea/sources/README.md) · [Recitation snapshots](quran-mathematical-claims/67-recitations-and-verse-numbering/README.md)

The original Python calculation example is available with its output. [Script](calculate.py) · [Result](results.txt)
