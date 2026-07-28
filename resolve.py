"""Phase 3: entity resolution — reconcile company names across EDGAR and news text.

Deliberately rules + fuzzy matching, NOT an LLM (see spec section 9): this mirrors
FJ's own custom soft-matching approach and is auditable (every match has a score).
"""
import re
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz

SUFFIX_RE = re.compile(
    r"\b(inc|incorporated|corp|corporation|co|company|llc|ltd|holdings|group|technologies)\b\.?",
    re.IGNORECASE,
)


def normalize(name: str) -> str:
    name = name.lower()
    name = SUFFIX_RE.sub("", name)
    name = re.sub(r"[^a-z0-9 ]", " ", name)
    return re.sub(r"\s+", " ", name).strip()


def find_mentions(canonical_names: list, raw_text_dir: Path, threshold: int = 85) -> list:
    """Scan scraped text for fuzzy mentions of each canonical company name."""
    norm_lookup = {c: normalize(c) for c in canonical_names}
    mentions = []
    for txt_path in sorted(raw_text_dir.glob("*.txt")):
        text = txt_path.read_text(encoding="utf-8")
        candidates = set(re.findall(r"[A-Z][a-zA-Z]*(?:\s+(?:&\s+)?[A-Z][a-zA-Z]*){0,3}", text))
        for candidate in candidates:
            norm_candidate = normalize(candidate)
            if not norm_candidate:
                continue
            best_name, best_score = None, 0
            for canonical, norm_canonical in norm_lookup.items():
                score = fuzz.token_sort_ratio(norm_candidate, norm_canonical)
                if score > best_score:
                    best_name, best_score = canonical, score
            if best_name and best_score >= threshold:
                mentions.append({
                    "raw_name": candidate,
                    "canonical_name": best_name,
                    "match_score": best_score,
                    "source": txt_path.stem,
                })
    return mentions


def resolve(edgar_csv: Path, raw_text_dir: Path) -> pd.DataFrame:
    edgar_df = pd.read_csv(edgar_csv)
    rows = [
        {"raw_name": r["company"], "canonical_name": r["company"], "match_score": 100, "source": "edgar"}
        for _, r in edgar_df.iterrows()
    ]
    if raw_text_dir.exists():
        rows.extend(find_mentions(edgar_df["company"].tolist(), raw_text_dir))
    return pd.DataFrame(rows).drop_duplicates(subset=["raw_name", "canonical_name", "source"])


if __name__ == "__main__":
    df = resolve(Path("data/edgar_financials.csv"), Path("data/raw_text"))
    out_path = Path("data/company_resolved.csv")
    df.to_csv(out_path, index=False)
    print(f"Wrote {len(df)} resolved rows to {out_path} "
          f"({df['canonical_name'].nunique()} unique companies).")
