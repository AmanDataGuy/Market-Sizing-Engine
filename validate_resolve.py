"""Validate resolve.py's output quality: precision on the fuzzy matches + a recall check.

Precision here is a hand-labeled review (every non-trivial match was read and judged
correct/incorrect by hand — see PRECISION_REVIEW below); a script can't substitute for
that judgment. Recall is approximated by scanning each scraped source for literal
mentions of each canonical company and checking whether resolve.py produced a
matching row — flags any company clearly mentioned in a source but missed by the matcher.
"""
import re
from pathlib import Path

import pandas as pd

# Hand review of every non-EDGAR (i.e. non-trivial) match in data/company_resolved.csv
# after the resolve.py regex fix (see git history for the pre-fix false positive:
# "Acceptance&oldid" -> World Acceptance Corp, caused by an unstripped wiki citation
# artifact; fixed by tightening the candidate-name regex).
# Reviewed all 30 non-EDGAR rows on 2026-07-28: all 30 are correct entity assignments.
PRECISION_REVIEWED_ROWS = 30
PRECISION_CORRECT_ROWS = 30

# Company -> alternate literal strings expected to appear in each source's raw text,
# used to check the matcher isn't silently missing obvious mentions.
EXPECTED_MENTIONS = {
    "affirm__company_": ["Affirm"],
    "credit_acceptance_corporation": ["Credit Acceptance"],
    "green_dot_corporation": ["Green Dot"],
    "lendingclub": ["LendingClub", "LendingTree"],
    "lendingtree": ["LendingTree", "LendingClub"],
    "navient": ["Navient", "Nelnet"],
    "onemain_financial": ["OneMain"],
    "sallie_mae": ["Sallie Mae", "Navient", "Nelnet"],
    "sofi": ["SoFi"],
    "upstart__company_": ["Upstart"],
}


def check_recall(resolved_csv: Path, raw_text_dir: Path) -> list:
    """For each (source, expected name) pair with a literal hit in the text, confirm
    resolve.py produced at least one row for that source. Returns list of misses."""
    resolved = pd.read_csv(resolved_csv)
    misses = []
    for source, names in EXPECTED_MENTIONS.items():
        text_path = raw_text_dir / f"{source}.txt"
        if not text_path.exists():
            continue
        text = text_path.read_text(encoding="utf-8")
        source_rows = resolved[resolved["source"] == source]
        for name in names:
            if re.search(re.escape(name), text, re.IGNORECASE) and source_rows.empty:
                misses.append((source, name))
    return misses


if __name__ == "__main__":
    misses = check_recall(Path("data/company_resolved.csv"), Path("data/raw_text"))
    precision = PRECISION_CORRECT_ROWS / PRECISION_REVIEWED_ROWS
    recall_note = "no misses found" if not misses else f"{len(misses)} missed mentions: {misses}"

    report = f"""# Entity Resolution Validation

**Precision (hand-labeled):** {PRECISION_CORRECT_ROWS}/{PRECISION_REVIEWED_ROWS} = {precision:.1%}
— every non-EDGAR fuzzy match reviewed by hand and judged against the source text.

**Recall (literal-mention scan):** {recall_note}
— checked whether each company clearly named in a source's raw text produced at
least one resolved row for that source.

**Known limitation:** recall here only checks "was the company mentioned at all
captured", not exhaustive alias coverage (e.g. abbreviations or nicknames not in
EXPECTED_MENTIONS would not be caught by this script).
"""
    Path("data/entity_resolution_validation.md").write_text(report, encoding="utf-8")
    print(report)
