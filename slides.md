---
marp: true
title: US Fintech & Consumer Lenders — Market Sizing
---

# US Fintech & Consumer Lenders
## Market Sizing from Public Data

How big is this market, and how confident are we — using only SEC EDGAR
filings and public industry pages?

---

## Method

1. **Pull filings** — SEC EDGAR company-facts API, 20 public lenders
2. **Pull publications** — 10 public pages (news/industry)
3. **Entity resolution** — rules + fuzzy matching (rapidfuzz), *not* an LLM
4. **LLM synthesis** — unstructured text → structured takeaways (Pydantic)
5. **Size the market** — bottom-up + top-down, reconciled, with a range
6. **This memo/deck**

---

## Headline Result

**$27.5B – $37.5B, evidence points to the top (≥ ~$37B)**

![Sensitivity range](figures/sensitivity_range.png)

Bottom-up floor ($37.2B, sum of 19 tracked companies' latest fiscal-year revenue)
sits 14% above the top-down mid case — the 65% share assumption looks low
(bottom-up implies ~74% of a $50B TAM).

---

## Competitive Landscape

![Revenue by company](figures/revenue_by_company.png)

Top 5: OneMain Holdings ($5.5B), Affirm ($4.3B), FirstCash Holdings ($3.7B),
SoFi ($3.6B), Enova International ($3.2B).

---

## Data Quality & Caveats

- **Entity resolution:** 100% precision (30/30 hand-reviewed matches), no
  recall misses on a literal-mention scan — see `data/entity_resolution_validation.md`
- **LLM synthesis:** 96% of takeaways (24/25) are complete, source-grounded
  claims on hand review — see `data/llm_synthesis_validation.md`
- **Known gaps:** CURO excluded (bankrupt 2024, no filings); $50B TAM is a
  working assumption, not a licensed third-party figure
- **Revenue fix:** SoFi was first read as $0.6B (fee-only XBRL tag) vs $3.6B
  total — fixed in `pull_edgar.py`, which moved bottom-up from $32.1B to $37.2B
- **Every number traces back to EDGAR or a cited public page** — no LLM ever
  invents a market-size figure
