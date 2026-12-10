# Day and month counts under Arabic grammar

This audit expands the claims about [365 days](../02-day-and-days/README.md), [12 months](../03-month-and-months/README.md) and [354 Hijri days and a 29-day month](../36-hijri-day-counts/README.md). It classifies Corpus words by lemma, grammatical number, part of speech, case, definite article and attached pronoun. It then searches complete written words in two Tanzil editions and compares the eight resulting word categories verse by verse.

## Which rules produce the claimed numbers?

| Claim | Result under the specified rule | What changes the count |
|---|---|---|
| Day 365 | 365 singular *yawm* tokens without an attached possessive pronoun, including noun and time-adverb tags | Adding the ten possessive tokens gives 375. Counting only the noun tag among the 365 gives 287. These 365 tokens occupy 341 verses. |
| Days 30 | 27 broken plural tokens plus three grammatical dual tokens | The plural alone gives 27. A dual token means “two days” but contributes one word to a word tally. |
| Days 29 | 26 tokens tagged masculine plural plus three dual tokens | The shared spelling أَيَّامًا at 3:24 carries the Corpus feminine-plural tag and is omitted by that rule. It looks identical to the masculine-plural-tagged token at 2:184. Counting all plural tags plus dual gives 30. |
| Month 12 | 12 singular *shahr* tokens across case, article and prefix choices | Six have the article. Adding two duals and seven plurals gives 21 tokens across 17 verses. The 12 singular tokens occur in nine verses. |
| Hijri 354 | 274 singular tokens after the article and bare accusative *yawman* exclusions, plus 70 “that-day” compounds and ten possessive tokens | The selected set replaces 91 tokens of the 365 rule with 80 tokens. The compound is a separate Corpus lemma. The 354 and 365 recipes count overlapping selections of the same text. |

The two orthographic searches independently reproduce the Corpus counts covering **496 word positions** across the disjoint categories. The exact spelling counts agree with the Corpus in every verse for those categories, even when editions space other words differently. Both Tanzil editions use the same Quranic textual tradition. This comparison checks consistent text and annotation handling within that tradition. [Input editions, versions and checksums](../01-land-and-sea/sources/README.md)

## What the grammar changes

- **Clitics.** وَبِالْيَوْمِ in 2:8 is one written word and has the segments *wa* + *bi* + *al* + *yawm*. A search for standalone يوم / اليوم omits it. The audit counts the selected stem position once. [Corpus 2:8:7](https://corpus.quran.com/wordmorphology.jsp?location=%282%3A8%3A7%29)
- **Possessive suffixes.** يَوْمُكُمُ (*your day*) in 21:103 is singular. The 365 rule excludes this word and other singulars with an attached possessive pronoun. All ten suffix-bearing examples use “their” or plural “your.” [Quran 21:103](https://quran.com/21/103)
- **Plural versus dual.** أَيَّامًا is a broken plural. يَوْمَيْنِ in 41:12 is dual. The one-token match at 3:24 is classified as plural by spelling regardless of the Corpus's different gender feature. The 29 count depends on the feature selection, rather than on a spelling distinction between two plurals. [Corpus 3:24:8](https://corpus.quran.com/wordmorphology.jsp?location=%283%3A24%3A8%29) · [Corpus 2:184:1](https://corpus.quran.com/wordmorphology.jsp?location=%282%3A184%3A1%29) · [Quran 41:12](https://quran.com/41/12)
- **Compound and context.** The joined form يَوْمَئِذٍ in 75:10 has its own time-adverb lemma in the Corpus. It has no Y-W-M root tag in this dataset. It contributes to the 354 recipe. The separate unpossessed singulars include 13 adjacent occurrences of *yawm al-dīn* and 70 of *yawm al-qiyāmah* when the following noun is the specified definite genitive lemma. “Day” also occurs in duration-comparison verses such as 22:47 and 70:4. These checks identify particular constructions and examples. They do not attempt a complete semantic classification of every verse. [Quran 75:10](https://quran.com/75/10) · [Quran 1:4](https://quran.com/1/4) · [Quran 22:47](https://quran.com/22/47) · [Quran 70:4](https://quran.com/70/4)
- **Construct phrases and case.** 9:36 first uses the plural الشُّهُورِ and then the singular accusative شَهْرًا after ٱثْنَا عَشَرَ, “twelve.” That singular is the numeral's counted noun (*tamyīz*), so a plural meaning in translation does not make it grammatically plural. In 2:185, شَهْرُ رَمَضَانَ is a construct phrase (*iḍāfa*). It lacks the article on شَهْرُ and is definite through its complement. The “without article” category tests the presence of a written article only. [Quran 9:36](https://quran.com/9/36) · [Quran 2:185](https://quran.com/2/185)
- **Orthography and false positives.** The Uthmani edition writes بِأَيَّىٰمِ at 14:5 and Simple Plain uses بِأَيَّامِ. The whole-word patterns recognize both forms. A raw substring search for يوم also matches الْقَيُّومُ three times. A search for أيام can pick up الْأَيَامَىٰ, “the unmarried,” at 24:32. The whole-word rules reject those false positives. [Quran 14:5](https://quran.com/14/5) · [Quran 2:255](https://quran.com/2/255) · [Quran 24:32](https://quran.com/24/32)

A lexical tally counts written tokens under a stated rule. Calendar values measure durations and depend on the calendar. For example, common and leap years differ, and lunar months can have 29 or 30 days. [U.S. Naval Observatory, Introduction to Calendars](https://aa.usno.navy.mil/faq/calendars)

## Reproduce and inspect

Run `python3 verify.py`. In the results table, the comparison target for spelling rows is the count independently computed from the Corpus, and zero disagreements is the test for agreement by verse. The grammar table pairs each Corpus token with the spelling match of the same category in the same verse, in occurrence order. It keeps the Corpus word index separate from each edition's token positions in the occurrence table.

[Computed results](results.md) · [Occurrence evidence](occurrences.tsv) · [Token-level grammar and spelling](grammar.tsv) · [Compact grammar breakdown](grammar-breakdown.tsv)

[Corpus morphology documentation](https://corpus.quran.com/documentation/morphology.jsp) · [Corpus Y-W-M root](https://corpus.quran.com/qurandictionary.jsp?q=ywm) · [Corpus SH-H-R root](https://corpus.quran.com/qurandictionary.jsp?q=%24hr) · [Published 354 and 29 rules](https://github.com/ysirblack/why-quran-is-miracle/blob/949160de87b8810f73cd94ac4e8ec8b091f7e46f/miracles/04_yearly_cycles/hijri_354/README.md)
