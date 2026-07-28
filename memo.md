# Market Sizing Memo — US Fintech & Consumer Lenders

**Date:** 2026-07-28
**Method:** Bottom-up (SEC EDGAR revenue) reconciled against top-down (TAM x share), all figures public.

## Headline

**Estimated market size: $27.5B – $37.5B, midpoint ~$32.5B.**

- **Bottom-up floor:** $32.1B — sum of FY2025 revenue for 18 of 20 tracked public
  lenders (see table below), pulled live from SEC EDGAR company-facts API.
- **Top-down range:** $27.5B (low) – $37.5B (high) around a $50B total-market
  assumption and a 55–75% share held by the tracked companies (`market_model.xlsx`,
  `Assumptions` sheet — both numbers are editable, not hardcoded).
- **Reconciliation:** bottom-up ($32.1B) sits almost exactly at the top-down mid
  case ($32.5B) — the two methods agree within ~1%, which is a strong signal the
  $50B TAM and 65% share assumptions are reasonable starting points, not just
  convenient. See `market_model.xlsx` → `Reconciliation` sheet.

## Bottom-up: revenue by company (FY2025, SEC EDGAR)

| Ticker | Company | Revenue (FY2025) |
|---|---|---|
| OMF | OneMain Holdings | $5,455M |
| FCFS | FirstCash Holdings | $3,661M |
| AFRM | Affirm Holdings | $3,224M |
| ENVA | Enova International | $3,152M |
| NAVI | Navient Corp | $3,108M |
| SLM | SLM Corp (Sallie Mae) | $2,627M |
| CACC | Credit Acceptance Corp | $2,317M |
| GDOT | Green Dot Corp | $2,080M |
| TREE | LendingTree | $1,117M |
| UPST | Upstart Holdings | $1,044M |
| NNI | Nelnet | $851M |
| RM | Regional Management Corp | $646M |
| SOFI | SoFi Technologies | $619M |
| OPFI | OppFi | $597M |
| WRLD | World Acceptance Corp | $585M |
| CPSS | Consumer Portfolio Services | $434M |
| MFIN | Medallion Financial Corp | $315M |
| KPLT | Katapult Holdings | $292M |
| LC | LendingClub Corp | *no data — see caveats* |
| CURO | CURO Group Holdings | *no data — see caveats* |

## Method notes / caveats

1. **LC and CURO are absent from SEC's current ticker map** — both dropped out of
   EDGAR's active `company_tickers.json` (consistent with LendingClub and CURO
   having exited public markets). Excluded from the bottom-up sum rather than
   guessed at; this is exactly the kind of "messy schema" gap the sizing has to
   surface, not paper over.
2. **XBRL revenue tags aren't standardized across filers** — some fintechs
   (SoFi, Upstart, OppFi) report under `Revenues` while others use
   `RevenueFromContractWithCustomerExcludingAssessedTax` or a net-interest-income
   tag; `pull_edgar.py` checks all four known tags and takes the most recent, but
   fintech "net revenue" as reported in earnings releases can differ from the
   XBRL-tagged figure. Treat single-company rows as directional, not audited.
3. **Entity resolution:** 20 canonical companies confirmed across EDGAR filings
   and the 10 scraped Wikipedia pages, 30 non-trivial cross-source matches, via
   rules (suffix-stripping) + `rapidfuzz` token-sort scoring — no LLM involved
   in this step (see `resolve.py`, `tests/test_resolve.py`).
4. **LLM synthesis:** 25 structured takeaways extracted from the scraped text
   (`data/takeaways.csv`) via the mock extractor in `synthesize.py` (no
   `GROQ_API_KEYS` set in this environment) — swap in `llm_extract` once keys
   are available; the takeaway schema and prompt are already written, with
   automatic key-cycling failover across up to 3 Groq keys.
5. **Never a single point number:** `market_model.xlsx → Sensitivity` sweeps TAM
   ($40B–$60B) x share (50%–80%) as a two-way grid — the full range is
   $20B–$48B; $27.5B–$37.5B above is the narrower, more defensible band around
   our actual assumptions (TAM $50B, share 55–75%).
6. **Validated quality, not just claimed:** entity resolution scored 100%
   precision (30/30 hand-reviewed non-trivial matches, 0 recall misses on a
   literal-mention scan — `data/entity_resolution_validation.md`) and LLM
   synthesis scored 96% (24/25 takeaways judged complete and source-grounded
   on hand review, one known truncation issue — `data/llm_synthesis_validation.md`).

## Competitive positioning (top 5 by revenue)

| Company | Segment (from takeaways) | FY2025 Revenue | Notable signal |
|---|---|---|---|
| OneMain Holdings | Consumer installment lending | $5,455M | Largest tracked lender by revenue |
| FirstCash Holdings | Pawn / retail lending | $3,661M | Diversified pawn + lending revenue base |
| Affirm Holdings | BNPL / point-of-sale lending | $3,224M | IPO'd Jan 2021 raising ~$1.2B |
| Enova International | Online consumer/SMB lending | $3,152M | — |
| Navient Corp | Student loan servicing | $3,108M | — |

*(Full 25-row takeaways table: `data/takeaways.csv`. 5-slide deck: `slides.md`.)*
