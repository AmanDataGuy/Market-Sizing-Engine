"""Shared config for the market-sizing pipeline: US fintech / consumer lenders."""

MARKET_NAME = "US Fintech & Consumer Lenders"

# Ticker -> company (as commonly known in press/filings). ~20 bounded set.
COMPANIES = {
    "SOFI": "SoFi Technologies Inc",
    "UPST": "Upstart Holdings Inc",
    "LC": "LendingClub Corp",
    "AFRM": "Affirm Holdings Inc",
    "ENVA": "Enova International Inc",
    "OPFI": "OppFi Inc",
    "WRLD": "World Acceptance Corp",
    "RM": "Regional Management Corp",
    "CURO": "CURO Group Holdings Corp",
    "KPLT": "Katapult Holdings Inc",
    "GDOT": "Green Dot Corp",
    "TREE": "LendingTree Inc",
    "MFIN": "Medallion Financial Corp",
    "FCFS": "FirstCash Holdings Inc",
    "OMF": "OneMain Holdings Inc",
    "CACC": "Credit Acceptance Corp",
    "CPSS": "Consumer Portfolio Services Inc",
    "NAVI": "Navient Corp",
    "SLM": "SLM Corp (Sallie Mae)",
    "NNI": "Nelnet Inc",
}

# Tickers whose SEC ticker-map entry no longer points at the filer holding the latest 10-K.
CIK_OVERRIDES = {
    "LC": 1409970,  # LendingClub renamed to Happen, Inc. (HAPN); same CIK
    # shortcut: Navient Holdings (new CIK) has no 10-K yet; drop once it files one.
    "NAVI": 1593538,
}

SEC_USER_AGENT = "Market Sizing Engine research@example.com"

# Public pages (news / industry, non-EDGAR) used for the LLM-synthesis phase.
NEWS_SOURCES = [
    "https://en.wikipedia.org/wiki/SoFi",
    "https://en.wikipedia.org/wiki/Upstart_(company)",
    "https://en.wikipedia.org/wiki/LendingClub",
    "https://en.wikipedia.org/wiki/Affirm_(company)",
    "https://en.wikipedia.org/wiki/OneMain_Financial",
    "https://en.wikipedia.org/wiki/Credit_Acceptance_Corporation",
    "https://en.wikipedia.org/wiki/LendingTree",
    "https://en.wikipedia.org/wiki/Green_Dot_Corporation",
    "https://en.wikipedia.org/wiki/Navient",
    "https://en.wikipedia.org/wiki/Sallie_Mae",
]
