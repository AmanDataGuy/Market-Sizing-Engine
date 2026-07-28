# LLM Synthesis Validation

**Sample-validation accuracy (hand-reviewed):** 24/25 = 96.0%
of takeaways have a complete, non-truncated, source-grounded notable_quote.

**Known issues in this sample:**
- lendingtree row 10: "Subsequent acquisitions include CompareCards (2016)," — truncated mid-list; the dangling-ending filter doesn't catch a trailing comma

**Known limitation — claimed_market_segment:** the mock extractor hardcodes this
field to a single value for every row; it is not a genuine per-row extraction. This
field should be treated as a placeholder until `llm_extract` (real Groq call, see
synthesize.py) replaces the mock — set GROQ_API_KEY(S) to enable it.
