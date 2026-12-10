# Recitations, grammar, and native verse numbering

This audit extends the Tanzil Ḥafṣ spelling checks to five other transmissions and two additional Ḥafṣ transcriptions. It reads each source's native chapter and verse numbers. For selected comparisons it uses that source's `number_in_hafs` cross-reference and reports the mapped native positions. A version can join or split verse boundaries relative to the Ḥafṣ numbering, so mapped passages and native verse ordinals are separate measures.

- **Verse totals and chapter parity.** The Tanzil and both Qur’anpedia Ḥafṣ files give 6,236 verses and the 57:57 split. The Shuʿbah snapshot also gives those numbers. Warsh and Qālūn give 6,214 and 61:53. Al-Dūrī gives 6,218 and 61:53. Al-Sūsī gives 6,217 and 60:54. These are observations about the native numbering of the specified digital sources.
- **Verse-ordinal comparisons.** The three Ḥafṣ inputs and Shuʿbah reproduce the 1,389 and 5,100 results at the passages mapped to 54:1 and 57:25. Warsh and Qālūn give 1,390 and 5,078. The report gives the al-Dūrī and al-Sūsī comparisons and the source mappings.
- **Grammar and word forms.** The aligned equivalent of Ḥafṣ 2:125 has the imperative *ittakhidhū* in Ḥafṣ and the perfect *ittakhadhū* in Warsh and Qālūn. The written consonants are the same. The vowel on خ distinguishes the forms. The aligned equivalent of 1:4 has long-vowel *mālik*, “Master/Owner,” in the Ḥafṣ snapshots and short-vowel *malik*, “King,” in several others. [Quran 2:125](https://quran.com/2/125) · [Quran 1:4](https://quran.com/1/4)

The report also records the selected verb in the passage aligned to 2:10 and the presence or absence of an attached *wa-* at the start of the passage aligned to 3:133. Mappings come from the pinned dataset. The audit covers four selected grammatical or orthographic examples. The Ḥafṣ Corpus tags used in other folders are specific to their annotated source.

Run `python3 verify.py`. [Computed results](results.md) · [Aligned words and forms](reading-evidence.tsv)

## Source credit and versions

The bundled Qur’anpedia data originates with **Qur’anpedia.net** digitizations cited by the Qur’an JSON project. The JSON files are verbatim snapshots from Qur’an JSON revision `6523a9ad3b73bb7e8cb3a9cdf0ea774b8bab3123`. The pinned metadata provides the full publisher notices and SHA-256 values used by the verifier. It describes the Ḥafṣ Nastaliq transcription as a digital file that differs from the printed edition. It is used as a numbering and spelling comparison here. [Qur’anpedia](https://quranpedia.net/) · [Qur’anpedia dump terms](https://api.quranpedia.net/dumps/LICENSE.md) · [Pinned Qur’an JSON snapshots](https://github.com/risan/quran-json/tree/6523a9ad3b73bb7e8cb3a9cdf0ea774b8bab3123/data/quranpedia) · [Bundled source metadata](sources/upstream-sources.json) · [Project license](sources/LICENSE.txt)

| Snapshot | Qur’anpedia dump version |
|---|---|
| Warsh | 2026-09-29 |
| QPC Ḥafṣ, Ḥafṣ Nastaliq, Qālūn, Shuʿbah, al-Dūrī | 2026-09-30 |
| Al-Sūsī | 2026-10-01 |
