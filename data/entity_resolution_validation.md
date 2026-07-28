# Entity Resolution Validation

**Precision (hand-labeled):** 30/30 = 100.0%
— every non-EDGAR fuzzy match reviewed by hand and judged against the source text.

**Recall (literal-mention scan):** no misses found
— checked whether each company clearly named in a source's raw text produced at
least one resolved row for that source.

**Known limitation:** recall here only checks "was the company mentioned at all
captured", not exhaustive alias coverage (e.g. abbreviations or nicknames not in
EXPECTED_MENTIONS would not be caught by this script).
