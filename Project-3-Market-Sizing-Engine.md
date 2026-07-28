# Project 3 — Market Sizing from Public Data + Entity Resolution

> **One-line pitch:** Size a market using only free public data (SEC EDGAR filings + a few news/industry pages), reconcile company names across those sources with fuzzy matching, use an LLM to turn unstructured filings/news text into a structured takeaways table, and deliver a bottom-up + top-down market-size estimate *with a confidence range* in an Excel model and a short memo.

**This file is the complete and only source of truth for building this project.** Keep it simple. This is the project that hits the JD's "screen scrapers, APIs," "identifying information sources," and "reviewing publications" lines — and it's the natural home for the LLM.

---

## 1. The business problem (and the FJ cases it mirrors)

Mirrors two FJ cases at once:
- **Market Sizing from public data** ([macro-projection case](https://fischerjordan.com/projecting-business-volumes-revenues-macroeconomic-data/)): size a market when no clean study exists, by combining and validating public sources.
- **Soft-Matching / Entity Resolution** ([case](https://fischerjordan.com/case-study-consolidation-multiple-public-data-sources-advanced-soft-matching-algorithms/)): FJ built a custom fuzzy matcher because "ABC & Co." vs "ABC & Company" and parent/subsidiary links break normal matching (VLOOKUP, R's `adist`). FJ even has a productized web-monitoring tool, **SiteTracker™**, for exactly this kind of public-data gathering.

**The question:** How big is market X (pick one — e.g. US fintech lenders, or a set of public SaaS companies in one segment), and how confident are we in that number, using only public data?

---

## 2. The data (real, free)

1. **SEC EDGAR API** — [sec.gov/edgar/sec-api-documentation](https://www.sec.gov/edgar/sec-api-documentation) and `https://data.sec.gov` (company facts: revenue, employees, segments). Free, no key, just set a `User-Agent`. This is your **API** source (JD: "APIs").
2. **A handful of industry/news pages** — fetch 5–15 public articles or a Wikipedia industry list for the same market. This is your **scraper** source (JD: "screen scrapers"), kept tiny on purpose.
3. Pick **one bounded market** with ~20–50 named companies so the whole thing is tractable.

---

## 3. What you build (6 simple phases)

| Phase | Do this | Tools | Done when |
|---|---|---|---|
| **1. Pull filings** | For your target companies, pull revenue / employee counts / segment data from EDGAR's company-facts API into a table. | requests, pandas | Structured financials table for all companies |
| **2. Pull publications** | Fetch 5–15 news/industry pages for the same market (raw text). | requests / a light scraper | Text saved per source |
| **3. Entity resolution** | Company names differ across EDGAR and news ("ABC Corp" / "ABC Corporation" / "ABC Inc"). Reconcile them into one canonical list with **fuzzy matching** (`rapidfuzz`) + simple normalization rules (strip Inc/Corp/LLC, lowercase). **Not an LLM** — this mirrors FJ's own custom-algorithm approach and shows real engineering. | rapidfuzz, pandas | One clean company table, sources merged, match quality reported |
| **4. LLM synthesis** | For the news/filings text, use an LLM to extract structured takeaways into a table: `company, claimed_market_segment, growth_signal, notable_quote`. This is the JD's "reviewing publications" — turning unstructured text into structured analysis, the one job an LLM genuinely does better than rules. Validate a sample by hand. | Anthropic Claude, Pydantic | Structured takeaways table; sample validated |
| **5. Size the market (with a range)** | **Bottom-up:** sum company revenues (from EDGAR) for the segment. **Top-down:** market total × estimated share. Reconcile the two. Put a **confidence interval** on the estimate (vary the key assumptions) — never a single point number. Build it in `market_model.xlsx` with toggleable assumptions. | openpyxl | Both estimates present; range shown; assumptions toggleable |
| **6. Memo** | 1-page memo (→PDF): the market-size estimate + range, method (bottom-up vs top-down), a one-page competitive table (companies × segment × size). | matplotlib | Client-grade; the number, the range, and the method are clear |

---

## 4. The LLM here (bounded and justified)

- **What it does:** unstructured text (filings narrative, news) → structured takeaways table. That's genuinely hard for rules and easy for an LLM.
- **What it does NOT do:** the entity resolution (rules + fuzzy matching — deliberately, because that's FJ's own engineering flex and an auditable method beats a black box), and it does NOT invent numbers (all sizing numbers come from EDGAR).
- Use structured output (JSON/tool-use) + Pydantic validation. Keep a `notable_quote` so every takeaway is auditable against the source. Report the sample-validation accuracy.

---

## 5. Tech stack (detailed — each tool maps to a JD skill)

| Tool | What it does here | JD skill it demonstrates |
|---|---|---|
| **Python 3.11** | Whole pipeline | "Strong programming skills", "Python" |
| **requests** | EDGAR API calls + fetching news pages | "APIs", "screen scrapers" |
| **rapidfuzz + rules** | Entity resolution — reconcile company names across sources | "understanding database structures", "combination" of data, soft-matching |
| **pandas** | Assemble/merge the source tables | "data extraction, validation, and combination" |
| **Anthropic Claude + Pydantic** | Unstructured filings/news text → structured takeaways table | "using LLMs and other generative AI tools", "reviewing publications" |
| **openpyxl** | Bottom-up + top-down sizing model with a confidence range | "complex Excel and Google Sheets models" |
| **matplotlib** | Competitive table / sizing chart for the memo | "creating strong client presentations" |
| **pytest** | One test on the matcher (do known variants resolve?) | engineering rigor / "attention to detail" |

**Skills count:** ~8 core JD skills — and it's the **only** project that covers **APIs, scrapers, source-identification, and publication review**. **No web app.**

## 5b. How to expand (simple base → advanced, only if you want to)

Ship the small version first (~20–50 companies, 5–15 pages). Later upgrades:

1. **Sensitivity table** on the market-size estimate — vary the share/growth assumptions and show the range moving (`$Xbn → $Ybn`). The single most senior addition.
2. **Bigger scraper / more sources** — add analyst reports, job postings, or product pages, and refresh on a schedule (hits the JD's "workflow systems"). This is the direction of FJ's own SiteTracker™ tool.
3. **Entity-resolution evaluation** — hand-label a sample of matches and report precision/recall, turning "I did fuzzy matching" into "94% precision".
4. **Triangulation** — reconcile bottom-up (sum of company revenues) vs. top-down (market × share) explicitly, and explain any gap. Consultants are judged on this.
5. **Macro-driven projection** — regress the market on a macro indicator (like FJ's <10%-quarterly-error case) to project it forward, not just size it today.

---

## 6. Repo structure

```
market-sizing/
├── README.md            # market chosen, method, estimate + range, match quality
├── requirements.txt
├── pull_edgar.py        # EDGAR company-facts → financials table
├── pull_news.py         # light scraper → raw text per source
├── resolve.py           # fuzzy entity resolution (rapidfuzz + rules)
├── synthesize.py        # LLM: text → structured takeaways (validated)
├── build_market_excel.py
├── market_model.xlsx
├── memo.md
├── figures/
└── tests/test_resolve.py
```

---

## 7. JD coverage

| JD item | Covered? |
|---|---|
| APIs | ● Strong (EDGAR) |
| Screen scrapers | ● Strong (news pages) |
| Identifying information sources | ● Strong (the whole premise) |
| Understanding DB structures / combining data | ● Strong (merging sources, entity resolution) |
| Reviewing publications (qualitative analysis) | ● Strong (LLM synthesis) |
| Using LLMs to solve business problems | ● Strong (bounded, measured) |
| Complex Excel model | ● Strong (bottom-up + top-down sizing, range) |
| Quantitative rigor | ◐ Medium (confidence range, sensitivity) |
| Client presentation | ◐ Medium (memo + competitive table) |
| R | ○ (Project 2) |

**This is the project that covers the JD lines the other two don't** — scrapers, APIs, source-identification, publication review.

---

## 8. Recruiter score (senior recruiter, Sr. Data Analyst, top MNC)

**As specified: 8 / 10.** It's the most "consulting-shaped" of the three — public-data market sizing is a real, common engagement, and doing entity resolution *with rules* (not an LLM) while using the LLM only for genuine text-synthesis shows judgement. The ceiling is that market sizing is inherently softer than the other two, so the rigor has to come from the confidence range and the auditable sources.

**To reach 10/10:**
1. **Show the range and what drives it** — a small sensitivity table ("if share assumption moves ±10pp, market size moves from $Xbn to $Ybn"). This is the single most senior thing you can add.
2. **Reconcile bottom-up vs top-down explicitly** — if they disagree, say why. Consultants are judged on triangulation.
3. **Report entity-resolution quality** — precision/recall on a hand-labelled sample of matches. Makes "I did fuzzy matching" into "I did fuzzy matching at 94% precision."
4. **Report the LLM synthesis accuracy** on a validated sample.
5. Add a **one-page competitive positioning table** + a **5-slide deck**.

---

## 9. Don't do this
- ❌ Don't use the LLM for entity resolution — rules/fuzzy matching is the point (and it's auditable). Using an LLM there is a downgrade.
- ❌ Don't let the LLM produce any market-size number — all numbers come from EDGAR.
- ❌ Don't present the market size as a single figure — always a range with named assumptions.
- ❌ Don't over-build the scraper — 5–15 pages is enough; this is an analysis project, not a data-engineering one.
- ❌ Don't forget the `User-Agent` header on EDGAR requests, or they'll block you.
