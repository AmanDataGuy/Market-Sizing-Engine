"""Phase 1: pull revenue from SEC EDGAR company-facts API for the target tickers.

SEC requires a descriptive User-Agent header on every request (config.SEC_USER_AGENT).
"""
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests

from config import CIK_OVERRIDES, COMPANIES, SEC_USER_AGENT

HEADERS = {"User-Agent": SEC_USER_AGENT}
TICKER_MAP_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik10}.json"

# XBRL tags checked in priority order — different filers tag revenue differently.
REVENUE_TAGS = [
    "Revenues",
    # Lenders like SoFi report total net revenue here; the ASC 606 tags below are fee revenue only.
    "RevenuesNetOfInterestExpense",
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "RevenueFromContractWithCustomerIncludingAssessedTax",
    "InterestAndDividendIncomeOperating",
]


def build_ticker_to_cik() -> dict:
    resp = requests.get(TICKER_MAP_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    rows = resp.json().values()
    return {row["ticker"].upper(): row["cik_str"] for row in rows}


# A 10-K "FY" entry can still be a quarter (e.g. Q4 disclosures); keep only ~12-month periods.
def _is_full_year(u: dict) -> bool:
    if "start" not in u:
        return False
    return (date.fromisoformat(u["end"]) - date.fromisoformat(u["start"])).days > 300


def latest_annual_revenue(facts: dict) -> tuple:
    """Return (revenue, fiscal_year, form, filed_date) from the most recent 10-K across all
    known revenue tags, or all-None. Filers switch tags over time, so a single tag's most
    recent entry can be years stale — compare across tags and take the globally latest."""
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    candidates = []
    for tag in REVENUE_TAGS:
        node = us_gaap.get(tag)
        if not node:
            continue
        candidates.extend(
            u
            for u in node.get("units", {}).get("USD", [])
            if u.get("form") == "10-K" and u.get("fp") == "FY" and _is_full_year(u)
        )
    if not candidates:
        return None, None, None, None
    # Latest year wins; within it the largest tag, since a total is never below its components
    # (e.g. SoFi: $3.6B net revenue vs $0.6B fee-only revenue).
    best = max(candidates, key=lambda u: (u["end"], u["val"]))
    return best["val"], best.get("fy"), best.get("form"), best.get("filed")


def pull_all() -> pd.DataFrame:
    ticker_to_cik = build_ticker_to_cik()
    rows = []
    for ticker, company in COMPANIES.items():
        cik = CIK_OVERRIDES.get(ticker) or ticker_to_cik.get(ticker)
        if cik is None:
            rows.append({"ticker": ticker, "company": company, "cik": None,
                         "revenue_usd": None, "fiscal_year": None, "form": None, "filed_date": None})
            continue
        cik10 = str(cik).zfill(10)
        resp = requests.get(FACTS_URL.format(cik10=cik10), headers=HEADERS, timeout=30)
        time.sleep(0.15)  # stay well under SEC's rate limit
        if resp.status_code != 200:
            rows.append({"ticker": ticker, "company": company, "cik": cik,
                         "revenue_usd": None, "fiscal_year": None, "form": None, "filed_date": None})
            continue
        revenue, fy, form, filed = latest_annual_revenue(resp.json())
        rows.append({
            "ticker": ticker, "company": company, "cik": cik,
            "revenue_usd": revenue, "fiscal_year": fy, "form": form, "filed_date": filed,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = pull_all()
    Path("data").mkdir(exist_ok=True)
    out_path = Path("data/edgar_financials.csv")
    df.to_csv(out_path, index=False)
    missing = df["revenue_usd"].isna().sum()
    print(f"Wrote {len(df)} companies to {out_path} ({missing} missing revenue — check ticker/tag coverage).")
