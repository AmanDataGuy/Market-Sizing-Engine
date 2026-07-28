"""Phase 4: LLM synthesis — unstructured text -> structured takeaways table.

Per spec section 4/9: the LLM does NOT do entity resolution and NEVER invents market-size
numbers. It only turns prose into an auditable structured row (every row keeps a notable_quote
so it can be checked against the source).

No GROQ_API_KEY(S) set yet -> falls back to a deterministic mock extractor so the pipeline
stays runnable end to end. Swap in the real call once keys are available.

Set GROQ_API_KEYS as a comma-separated list (up to 3 keys) to cycle through them: if a key
is rate-limited or out of credits, the next call rotates to the next key instead of blocking.
A single GROQ_API_KEY also works for one key.
"""
import os
from pathlib import Path

import pandas as pd
from pydantic import BaseModel

GROQ_KEYS = [
    k.strip()
    for k in os.environ.get("GROQ_API_KEYS", os.environ.get("GROQ_API_KEY", "")).split(",")
    if k.strip()
]
_key_index = [0]  # mutable box so the rotation persists across calls in this process
FAILOVER_SIGNALS = ("rate_limit", "quota", "429", "insufficient", "credit")


class Takeaway(BaseModel):
    company: str
    claimed_market_segment: str
    growth_signal: str
    notable_quote: str
    source: str


GROWTH_KEYWORDS = ["growth", "grew", "expand", "increase", "launch", "acquisition", "IPO"]
# ". "-splitting breaks on abbreviations/dates (e.g. "launched on May 2007" -> "launched on").
# A sentence ending in one of these dangling words is a truncated fragment, not a full claim.
DANGLING_ENDINGS = {"a", "an", "the", "on", "in", "at", "with", "for", "and", "of", "to", "its", "into"}


def mock_extract(text: str, source: str) -> list:
    """Rule-based stand-in for the LLM call: the sentence *containing* a growth keyword
    becomes a takeaway (not just a paragraph's first sentence, which is often an
    unrelated fragment). Replace with `llm_extract` once a key is set."""
    company = source.replace("_", " ").title()
    takeaways = []
    for para in text.split("\n"):
        if len(para) < 30:
            continue
        for sentence in para.split(". "):
            sentence = sentence.strip()
            if len(sentence) < 25:
                continue
            if not sentence[0].isupper() and sentence[0] not in '"“':
                continue  # dangling mid-sentence fragment, not a clean quote
            if sentence.rstrip('."”').rsplit(" ", 1)[-1].lower() in DANGLING_ENDINGS:
                continue  # truncated by the naive ". " split (abbreviation/date), not a full claim
            if any(k.lower() in sentence.lower() for k in GROWTH_KEYWORDS):
                takeaways.append(Takeaway(
                    company=company,
                    claimed_market_segment="fintech / consumer lending",
                    growth_signal=sentence[:200],
                    notable_quote=sentence[:200],
                    source=source,
                ))
                break  # one takeaway per paragraph, keep it bounded
    return takeaways[:3]  # keep it bounded per source


def _call_groq_with_failover(prompt: str) -> str:
    """Call Groq's chat completions, rotating to the next key in GROQ_KEYS on a
    rate-limit/quota/credit error instead of blocking the whole run."""
    from groq import Groq

    if not GROQ_KEYS:
        raise RuntimeError("No GROQ_API_KEY(S) set")

    last_err = None
    for _ in range(len(GROQ_KEYS)):
        key = GROQ_KEYS[_key_index[0] % len(GROQ_KEYS)]
        client = Groq(api_key=key)
        try:
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1024,
                response_format={"type": "json_object"},
            )
            return resp.choices[0].message.content
        except Exception as e:
            last_err = e
            if any(signal in str(e).lower() for signal in FAILOVER_SIGNALS):
                _key_index[0] += 1  # rotate to the next key and retry
                continue
            raise
    raise RuntimeError(f"All {len(GROQ_KEYS)} Groq keys exhausted") from last_err


def llm_extract(text: str, source: str) -> list:
    """Real path: Groq structured-output extraction, used once GROQ_API_KEY(S) is set."""
    import json

    company = source.replace("_", " ").title()
    prompt = (
        f"Extract up to 3 takeaways about {company} from the text below. Respond with a JSON "
        'object of the form {"takeaways": [...]}, each item having keys company, '
        "claimed_market_segment, growth_signal, notable_quote. "
        "notable_quote must be a verbatim short quote from the text.\n\n" + text[:6000]
    )
    content = _call_groq_with_failover(prompt)
    items = json.loads(content).get("takeaways", [])
    return [Takeaway(**item, source=source) for item in items]


def synthesize_all(raw_text_dir: Path) -> pd.DataFrame:
    extractor = llm_extract if GROQ_KEYS else mock_extract
    rows = []
    for txt_path in sorted(raw_text_dir.glob("*.txt")):
        text = txt_path.read_text(encoding="utf-8")
        for t in extractor(text, txt_path.stem):
            rows.append(t.model_dump())
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = synthesize_all(Path("data/raw_text"))
    out_path = Path("data/takeaways.csv")
    df.to_csv(out_path, index=False)
    mode = f"Groq LLM ({len(GROQ_KEYS)} key(s))" if GROQ_KEYS else "mock (no GROQ_API_KEY(S) set)"
    print(f"Wrote {len(df)} takeaways to {out_path} using {mode} extraction.")
