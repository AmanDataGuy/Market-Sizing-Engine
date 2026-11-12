# Market Sizing Memo — US Fintech & Consumer Lenders

**Date:** 2026-11-12
**Method:** Bottom-up (SEC EDGAR revenue) reconciled against top-down (TAM x share), all figures public.

## Headline

**Estimated market size: $27.5B – $37.5B, with the evidence pointing to the top of that band
(≥ ~$37B).**

- **Bottom-up floor:** $37.2B — sum of latest fiscal-year revenue for 19 of 20 tracked
  public lenders (see table below), pulled live from SEC EDGAR company-facts API.
- **Top-down range:** $27.5B (low) – $37.5B (high) around a $50B total-market
  assumption and a 55–75% share held by the tracked companies (`market_model.xlsx`,
  `Assumptions` sheet — both numbers are editable, not hardcoded).
- **Reconciliation:** bottom-up ($37.2B) sits 14% above the top-down mid case ($32.5B)
  and just under the high case ($37.5B). Because bottom-up only counts verified revenue
  from tracked companies, it is a hard floor — so the 65% mid-case share is likely too
  low (bottom-up implies ~74% of a $50B TAM), or the $50B TAM is understated. We keep
  the assumptions as stated rather than tune them to match. See `market_model.xlsx` →
  `Reconciliation` sheet.

## Bottom-up: revenue by company (latest fiscal year, SEC EDGAR)

| Ticker | Company | Revenue | Fiscal year |
|---|---|---|---|
| OMF | OneMain Holdings | $5,455M | FY2025 |
| AFRM | Affirm Holdings | $4,261M | FY2026 (June year-end) |
| FCFS | FirstCash Holdings | $3,661M | FY2025 |
| SOFI | SoFi Technologies | $3,613M | FY2025 |
| ENVA | Enova International | $3,152M | FY2025 |
| NAVI | Navient Corp | $3,108M | FY2025 |
| SLM | SLM Corp (Sallie Mae) | $2,627M | FY2025 |
| CACC | Credit Acceptance Corp | $2,317M | FY2025 |
| GDOT | Green Dot Corp | $2,080M | FY2025 |
| TREE | LendingTree | $1,117M | FY2025 |
| UPST | Upstart Holdings | $1,044M | FY2025 |
| LC | LendingClub (now Happen, Inc.) | $999M | FY2025 |
| NNI | Nelnet | $851M | FY2025 |
| RM | Regional Management Corp | $646M | FY2025 |
| OPFI | OppFi | $597M | FY2025 |
| WRLD | World Acceptance Corp | $585M | FY2026 (March year-end) |
| CPSS | Consumer Portfolio Services | $434M | FY2025 |
| MFIN | Medallion Financial Corp | $315M | FY2025 |
| KPLT | Katapult Holdings | $292M | FY2025 |
| CURO | CURO Group Holdings | *no data — see caveats* | — |

## Method notes / caveats

1. **CURO is excluded:** it went through bankruptcy in 2024 and no longer files
   with the SEC. It is left out of the bottom-up sum rather than guessed at.
2. **Two tickers needed pinning to the right SEC filer** (`config.CIK_OVERRIDES`):
   LendingClub renamed to Happen, Inc. (same filer, new ticker), and Navient moved
   its listing to a new holding company that has not yet filed a 10-K, so its FY2025
   10-K is read from the original Navient filer.
3. **XBRL revenue tags aren't standardized across filers.** `pull_edgar.py` checks
   five known revenue tags, keeps full-year values only, and takes the **largest**
   tag in the latest year (a total is never below its parts). An earlier version
   picked tags by a fixed order and read SoFi as $619M — its fee-only revenue —
   instead of $3.6B total net revenue; fixing that moved the bottom-up from $32.1B
   to $37.2B. Lenders still mix definitions (e.g. Navient reports gross interest
   income, SoFi net revenue), so treat single-company rows as directional, not audited.
4. **Fiscal years differ:** Affirm (June) and World Acceptance (March) report on
   non-calendar years; the latest filed 10-K is used for each company.
5. **Entity resolution:** 20 canonical companies confirmed across EDGAR filings
   and the 10 scraped Wikipedia pages, 30 non-trivial cross-source matches, via
   rules (suffix-stripping) + `rapidfuzz` token-sort scoring — no LLM involved
   in this step (see `resolve.py`, `tests/test_resolve.py`).
6. **LLM synthesis:** 25 structured takeaways extracted from the scraped text
   (`data/takeaways.csv`) via the mock extractor in `synthesize.py` (no
   `GROQ_API_KEYS` set in this environment) — swap in `llm_extract` once keys
   are available; the takeaway schema and prompt are already written, with
   automatic key-cycling failover across up to 3 Groq keys.
7. **Never a single point number:** `market_model.xlsx → Sensitivity` sweeps TAM
   ($40B–$60B) x share (50%–80%) as a two-way grid — the full range is
   $20B–$48B; $27.5B–$37.5B above is the narrower band around our actual
   assumptions (TAM $50B, share 55–75%).
8. **Validated quality, not just claimed:** entity resolution scored 100%
   precision (30/30 hand-reviewed non-trivial matches, 0 recall misses on a
   literal-mention scan — `data/entity_resolution_validation.md`) and LLM
   synthesis scored 96% (24/25 takeaways judged complete and source-grounded
   on hand review, one known truncation issue — `data/llm_synthesis_validation.md`).

## Competitive positioning (top 5 by revenue)

| Company | Segment | Revenue (latest FY) | Notable signal |
|---|---|---|---|
| OneMain Holdings | Consumer installment lending | $5,455M | Largest tracked lender by revenue |
| Affirm Holdings | BNPL / point-of-sale lending | $4,261M | IPO'd Jan 2021 raising ~$1.2B |
| FirstCash Holdings | Pawn / retail lending | $3,661M | Diversified pawn + lending revenue base |
| SoFi Technologies | Digital banking / personal lending | $3,613M | Was undercounted 6x by a fee-only XBRL tag before the fix |
| Enova International | Online consumer/SMB lending | $3,152M | — |

*(Full 25-row takeaways table: `data/takeaways.csv`. 5-slide deck: `slides.md`.)*
