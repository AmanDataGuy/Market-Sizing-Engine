"""
# test_pull_edgar.py - checks how pull_edgar picks one revenue number from messy XBRL facts

- Pure function tests on hand-built company-facts dicts; no network.
"""
from pull_edgar import latest_annual_revenue


# Build a minimal company-facts dict: {tag: [(start, end, val), ...]}, all 10-K / FY.
def facts(**tags):
    return {"facts": {"us-gaap": {
        tag: {"units": {"USD": [
            {"start": s, "end": e, "val": v, "form": "10-K", "fp": "FY", "fy": int(e[:4]), "filed": e}
            for s, e, v in rows
        ]}}
        for tag, rows in tags.items()
    }}}


def test_total_beats_fee_only_component_in_same_year():
    # SoFi shape: fee-only ASC 606 revenue is much smaller than total net revenue.
    f = facts(
        RevenueFromContractWithCustomerExcludingAssessedTax=[("2025-01-01", "2025-12-31", 619)],
        RevenuesNetOfInterestExpense=[("2025-01-01", "2025-12-31", 3613)],
    )
    assert latest_annual_revenue(f)[0] == 3613


def test_latest_year_wins_over_larger_stale_tag():
    f = facts(
        Revenues=[("2022-01-01", "2022-12-31", 9999)],
        InterestAndDividendIncomeOperating=[("2025-01-01", "2025-12-31", 3108)],
    )
    assert latest_annual_revenue(f)[:2] == (3108, 2025)


def test_quarter_inside_10k_is_ignored():
    f = facts(Revenues=[("2025-01-01", "2025-12-31", 400), ("2025-10-01", "2025-12-31", 900)])
    assert latest_annual_revenue(f)[0] == 400


def test_no_revenue_tags_returns_none():
    assert latest_annual_revenue({"facts": {}}) == (None, None, None, None)
