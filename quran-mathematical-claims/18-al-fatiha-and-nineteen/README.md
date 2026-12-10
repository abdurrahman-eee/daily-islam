# Al-Fātiḥah and multiples of 19

This audit covers all eleven numbered examples in *Surah Al-Fatiha: Divine Precision in Numbers*. Points 1–4 count letters, join chapter and verse numbers, multiply verse lengths, and join the lengths. The length product is divisible by 19 whenever one factor is 19, so it follows from the first observation.

Points 5–11 use verse lengths and Eastern Abjad values for differences, paired fields, reversal of fields, running totals, interleaved verse numbers, and a letter-by-letter encoding. Point 11 counts the letters of الله across the chapter and includes the lām count twice. The verifier strips marks, uses the shared Abjad mapping, and computes the full integers and remainders across 11 pinned text snapshots.

- **Tanzil Uthmani Minimal 1.1** reproduces all eleven printed results. **Tanzil Uthmani 1.0.2** reproduces points 1–10. **Tanzil Simple Plain 1.1** gives different figures for most of the new encodings. The remainder and integer are recorded separately because different integers can both be divisible by 19. [Source-by-source comparisons](article-comparisons.tsv)
- **Point 10.** The code starts with `17` and gives the published 274 digits and remainder 0 in Uthmani Minimal. Using only the chapter number `1` as the prefix, while keeping every verse field, gives 273 digits and remainder 15 in that edition.
- **Point 11.** The article folds أ and إ into ا. Under that rule Uthmani 1.0.2 gives `12122225` and remainder 16. NFC composes the alif with maddah in ٱلضَّآلِّينَ at 1:7 into آ. Folding that form into ا as well gives `12222225` and remainder 0. Uthmani Minimal gives the published value with the article’s replacement rule.

The comparisons use each source’s native verse boundaries. The Warsh, Qālūn, al-Dūrī and al-Sūsī files leave the Basmala outside the numbered verses of Al-Fātiḥah and split its ending into two verses.

Run `python3 verify.py` to regenerate the checks from the pinned Arabic text files. The article contains the formulas and printed outputs. Its Colab notebook was inaccessible from this environment.

[Computed results](results.md) · [Input sources](../01-land-and-sea/sources/README.md) · [Recitation sources and numbering](../67-recitations-and-verse-numbering/README.md) · [Base-letter comparison](../61-orthography-and-letter-counts/README.md)

[Quran chapter 1](https://quran.com/1) · [Published Al-Fātiḥah claims](https://github.com/M-Usman10/numerical-miracles-of-quran-articles/blob/206a79b2ceac23776d5404c351db780a1aad89fb/Surah%20Al-Fatiha%3A%20Divine%20Precision%20in%20Numbers.txt) · [Independent critique of 19 constructions](https://github.com/WinslowJosiah/nineteen-code/tree/bce9ce5dbbd269fed211da3bcbe939e1befef64f)
