"""Generate the two charts used in the memo/deck: revenue-by-company and the
sensitivity range. Kept separate from build_market_excel.py since these are for the
client-facing deck, not the working model.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from build_market_excel import SHARE_MID, SHARE_SWEEP, TAM_SWEEP, TOTAL_TAM_ESTIMATE_USD


def revenue_bar_chart(edgar_csv: Path, out_path: Path) -> None:
    df = pd.read_csv(edgar_csv).dropna(subset=["revenue_usd"]).sort_values("revenue_usd")
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(df["ticker"], df["revenue_usd"] / 1e9, color="#2f6f9f")
    ax.set_xlabel("Latest fiscal-year revenue (USD, billions)")
    ax.set_title("US Fintech & Consumer Lenders — Revenue by Company")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def sensitivity_range_chart(edgar_csv: Path, out_path: Path) -> None:
    df = pd.read_csv(edgar_csv).dropna(subset=["revenue_usd"])
    bottom_up = df["revenue_usd"].sum() / 1e9
    lo = min(TAM_SWEEP) * min(SHARE_SWEEP) / 1e9
    hi = max(TAM_SWEEP) * max(SHARE_SWEEP) / 1e9
    base = TOTAL_TAM_ESTIMATE_USD * SHARE_MID / 1e9

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.barh(["Top-down sensitivity range"], [hi - lo], left=[lo], color="#cfe3f0", height=0.5)
    ax.axvline(base, color="#2f6f9f", linestyle="--", label=f"Base case: ${base:,.0f}B")
    ax.axvline(bottom_up, color="#c0392b", linestyle="-", label=f"Bottom-up floor: ${bottom_up:,.0f}B")
    ax.set_xlabel("Market size (USD, billions)")
    # Escaped: two bare "$" would turn the text between them into matplotlib math mode.
    ax.set_title(f"Market Size Range: \\${lo:,.0f}B – \\${hi:,.0f}B")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    Path("figures").mkdir(exist_ok=True)
    revenue_bar_chart(Path("data/edgar_financials.csv"), Path("figures/revenue_by_company.png"))
    sensitivity_range_chart(Path("data/edgar_financials.csv"), Path("figures/sensitivity_range.png"))
    print("Wrote figures/revenue_by_company.png and figures/sensitivity_range.png")
