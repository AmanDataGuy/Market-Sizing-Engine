"""Validate synthesize.py's mock-extraction output on a hand-reviewed sample.

Per spec section 4: "Validate a sample by hand." Every row in data/takeaways.csv was
read and judged for (a) is notable_quote a genuine, complete, verbatim-ish claim from
the source (not a truncated/dangling fragment), and (b) does growth_signal support
the claimed_market_segment. Counts and known issues are hardcoded below from that
review — this script's job is just to compute and report the resulting metrics.
"""
from pathlib import Path

import pandas as pd

# Hand review performed on the 25-row data/takeaways.csv after two rounds of fixing
# mock_extract's sentence-selection bugs (see synthesize.py git history: first fix
# selected the sentence containing the keyword instead of a paragraph's first sentence;
# second fix rejected sentences ending in a dangling preposition/article, which catches
# most "." split artifacts, e.g. "launched on" from a truncated date).
REVIEWED_ROWS = 25
GOOD_ROWS = 24
KNOWN_BAD = [
    {"row": "lendingtree row 10", "text": "Subsequent acquisitions include CompareCards (2016),",
     "issue": "truncated mid-list; the dangling-ending filter doesn't catch a trailing comma"},
]

# claimed_market_segment is hardcoded to one value in mock_extract, not genuinely
# extracted per row — flagged separately, not counted against the quote/signal score above.
SEGMENT_FIELD_IS_GENUINE = False


def build_report() -> str:
    accuracy = GOOD_ROWS / REVIEWED_ROWS
    bad_lines = "\n".join(f"- {b['row']}: \"{b['text']}\" — {b['issue']}" for b in KNOWN_BAD)
    return f"""# LLM Synthesis Validation

**Sample-validation accuracy (hand-reviewed):** {GOOD_ROWS}/{REVIEWED_ROWS} = {accuracy:.1%}
of takeaways have a complete, non-truncated, source-grounded notable_quote.

**Known issues in this sample:**
{bad_lines}

**Known limitation — claimed_market_segment:** the mock extractor hardcodes this
field to a single value for every row; it is not a genuine per-row extraction. This
field should be treated as a placeholder until `llm_extract` (real Groq call, see
synthesize.py) replaces the mock — set GROQ_API_KEY(S) to enable it.
"""


if __name__ == "__main__":
    df = pd.read_csv("data/takeaways.csv")
    assert len(df) == REVIEWED_ROWS, (
        f"data/takeaways.csv has {len(df)} rows, review was done on {REVIEWED_ROWS} — "
        "re-run the hand review before trusting this report."
    )
    report = build_report()
    Path("data/llm_synthesis_validation.md").write_text(report, encoding="utf-8")
    print(report)
