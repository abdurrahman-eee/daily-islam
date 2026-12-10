# Cross-checking the Corpus annotations

The original word-frequency audits use the Quranic Arabic Corpus v0.4 segment table. This verifier also parses a separately exported table whose copyright header identifies it as morphology v0.5. It aligns all 128,219 segment coordinates and reruns 29 lexical selections by word reference. The two exports share the same Quran text and stem annotations. Agreement is a check against this export and its format.

The v0.5 mirror has 1,258 rows whose features lack a recognized `STEM`, `PREFIX` or `SUFFIX` record marker. For example, the v0.4 row at 2:102:62:2 has the form `hu,`, tag `PRON`, and features `STEM|POS:PRON|3MS`. The mirror row has `hu`, a blank tag, and features `PRON`. These differences can affect an analysis that assumes every word has a complete stem record. The script reports them as differences between exports and retains both rows in the evidence.

All 29 selected grammatical rules recovered the same exact word positions in both exports. That includes the singular-unpossessed *yawm* count, the Qurʾanic proper names, the genitive case filter for *al-barr/al-baḥr*, the two verb forms *qul/qālū*, and the selected proper-name, noun, and root counts. This control tests annotation and parsing across exports. The meaning of a matched word still depends on context.

Run `python3 verify.py`. The script checks the input SHA-256 values and decodes the newer table using its tab-delimited format and quoting. [Computed results](results.md) · [Segment differences](segment-differences.tsv) · [Differences for selected rules](rule-coordinate-differences.tsv)

## Source

The bundled mirror is byte-for-byte identical to the pinned Git object, including the copyright, GNU GPL notice, and Tanzil attribution in its header. The SHA-256 of the v0.5 file is `053e11580935cef5c8cf3d8636183b3644e831da8c6b04220dab6d95f869a00b`. [Bundled table](sources/quranic-corpus-morphology-0.5.csv) · [Pinned mirror](https://github.com/shamsuzzamansadi/quranic-corpus/blob/d48268e72d0bd5ab391c67d94cfa2b6635750012/website/static/data/quranic-corpus-morphology-0.5.csv) · [Original v0.4 source notes](../01-land-and-sea/sources/README.md) · [Quranic Arabic Corpus downloads](https://corpus.quran.com/download/)
