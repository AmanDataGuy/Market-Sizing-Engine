"""Phase 5: bottom-up + top-down market sizing model, with a confidence range (never a
single point number — see spec section 9) and toggleable assumptions.

Bottom-up: sum of company revenues (from EDGAR) attributable to the target segment.
Top-down: an estimated total addressable market x our companies' estimated share of it.
The two are reconciled explicitly on the Reconciliation sheet.
"""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

# Top-down assumptions — starting points, meant to be edited in the sheet itself.
TOTAL_TAM_ESTIMATE_USD = 50_000_000_000  # rough US fintech/consumer-lending TAM, editable
SHARE_LOW, SHARE_MID, SHARE_HIGH = 0.55, 0.65, 0.75  # our tracked companies' share of TAM

# Two-way sensitivity grid: sweep both assumptions instead of 3 fixed scenarios.
TAM_SWEEP = [40_000_000_000, 45_000_000_000, 50_000_000_000, 55_000_000_000, 60_000_000_000]
SHARE_SWEEP = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]


def build(edgar_csv: Path, out_path: Path) -> None:
    df = pd.read_csv(edgar_csv).dropna(subset=["revenue_usd"])
    bottom_up_total = df["revenue_usd"].sum()

    wb = Workbook()

    # --- Assumptions sheet ---
    ws = wb.active
    ws.title = "Assumptions"
    ws.append(["Assumption", "Value", "Notes"])
    ws.append(["Total market (TAM) estimate, USD", TOTAL_TAM_ESTIMATE_USD, "Edit this cell to re-run top-down"])
    ws.append(["Tracked-company share of TAM — low", SHARE_LOW, "Edit to move the range"])
    ws.append(["Tracked-company share of TAM — mid", SHARE_MID, ""])
    ws.append(["Tracked-company share of TAM — high", SHARE_HIGH, ""])
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # --- Bottom-up sheet ---
    ws2 = wb.create_sheet("Bottom-Up")
    ws2.append(["Ticker", "Company", "Fiscal Year", "Revenue (USD)"])
    for cell in ws2[1]:
        cell.font = Font(bold=True)
    for _, r in df.iterrows():
        ws2.append([r["ticker"], r["company"], r.get("fiscal_year"), r["revenue_usd"]])
    total_row = ws2.max_row + 1
    ws2.cell(row=total_row, column=2, value="TOTAL").font = Font(bold=True)
    ws2.cell(row=total_row, column=4,
             value=f"=SUM(D2:D{total_row - 1})").font = Font(bold=True)

    # --- Top-down sheet (formulas reference Assumptions so it's live-editable) ---
    ws3 = wb.create_sheet("Top-Down")
    ws3.append(["Scenario", "TAM (USD)", "Share", "Implied Market Size (USD)"])
    for cell in ws3[1]:
        cell.font = Font(bold=True)
    ws3.append(["Low", "=Assumptions!B2", "=Assumptions!B3", "=B2*C2"])
    ws3.append(["Mid", "=Assumptions!B2", "=Assumptions!B4", "=B3*C3"])
    ws3.append(["High", "=Assumptions!B2", "=Assumptions!B5", "=B4*C4"])

    # --- Reconciliation / sensitivity ---
    ws4 = wb.create_sheet("Reconciliation")
    ws4.append(["Method", "Low", "Mid", "High"])
    for cell in ws4[1]:
        cell.font = Font(bold=True)
    ws4.append(["Bottom-up (sum of tracked-company revenue)", bottom_up_total, bottom_up_total, bottom_up_total])
    ws4.append(["Top-down (TAM x share)", "='Top-Down'!D2", "='Top-Down'!D3", "='Top-Down'!D4"])
    ws4.append(["Gap (top-down - bottom-up)", "=B3-B2", "=C3-C2", "=D3-D2"])
    ws4.append([])
    ws4.append(["Read: bottom-up is a hard floor (only tracked, EDGAR-verified revenue)."])
    ws4.append(["Top-down range shows how sensitive the estimate is to the share assumption —"])
    ws4.append(["move Assumptions!B3:B5 to re-run the sensitivity live."])

    # --- Sensitivity sheet: two-way sweep, TAM x share, shows the range actually moving ---
    ws5 = wb.create_sheet("Sensitivity")
    ws5.append(["Market size (USD) by TAM (rows) x tracked-company share (columns)"])
    header_row = ["TAM \\ Share"] + [f"{s:.0%}" for s in SHARE_SWEEP]
    ws5.append(header_row)
    for cell in ws5[2]:
        cell.font = Font(bold=True)
    start_row = 3
    for i, tam in enumerate(TAM_SWEEP):
        row_idx = start_row + i
        row = [tam] + [tam * share for share in SHARE_SWEEP]
        ws5.append(row)
        ws5.cell(row=row_idx, column=1).font = Font(bold=True)
    ws5.append([])
    lo = min(TAM_SWEEP) * min(SHARE_SWEEP)
    hi = max(TAM_SWEEP) * max(SHARE_SWEEP)
    ws5.append([f"Full sweep range: ${lo/1e9:,.1f}B (TAM ${min(TAM_SWEEP)/1e9:.0f}B x {min(SHARE_SWEEP):.0%} share)"
                f" to ${hi/1e9:,.1f}B (TAM ${max(TAM_SWEEP)/1e9:.0f}B x {max(SHARE_SWEEP):.0%} share)."])
    implied_share = bottom_up_total / TOTAL_TAM_ESTIMATE_USD
    ws5.append([f"Bottom-up floor of ${bottom_up_total/1e9:.1f}B = {implied_share:.0%} of the"
                f" ${TOTAL_TAM_ESTIMATE_USD/1e9:.0f}B TAM base case (mid-case share assumption: {SHARE_MID:.0%})."])

    for ws_ in wb.worksheets:
        for col_cells in ws_.columns:
            length = max((len(str(c.value)) for c in col_cells if c.value is not None), default=10)
            ws_.column_dimensions[get_column_letter(col_cells[0].column)].width = min(length + 2, 60)

    wb.save(out_path)


if __name__ == "__main__":
    build(Path("data/edgar_financials.csv"), Path("market_model.xlsx"))
    print("Wrote market_model.xlsx")
