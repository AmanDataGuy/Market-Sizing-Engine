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

**$27.5B – $37.5B, midpoint ~$32.5B**

![Sensitivity range](figures/sensitivity_range.png)

Bottom-up floor ($32.1B, sum of 18 tracked companies' FY2025 revenue) sits
almost exactly on the top-down mid case — the two methods agree within ~1%.

---

## Competitive Landscape

![Revenue by company](figures/revenue_by_company.png)

Top 5: OneMain Holdings ($5.5B), FirstCash Holdings ($3.7B), Affirm ($3.2B),
Enova International ($3.2B), Navient ($3.1B).

---

## Data Quality & Caveats

- **Entity resolution:** 100% precision (30/30 hand-reviewed matches), no
  recall misses on a literal-mention scan — see `data/entity_resolution_validation.md`
- **LLM synthesis:** 96% of takeaways (24/25) are complete, source-grounded
  claims on hand review — see `data/llm_synthesis_validation.md`
- **Known gaps:** LC and CURO excluded (delisted from EDGAR's active ticker
  list); $50B TAM is a working assumption, not a licensed third-party figure
- **Every number traces back to EDGAR or a cited public page** — no LLM ever
  invents a market-size figure
