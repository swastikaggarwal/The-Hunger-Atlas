"""
Step 5d - Seasonality: which months are hardest?
=================================================
Answers the "which seasons" question using the 495k WFP monthly price records
- the only within-year data in the project.

Method: each (commodity, market) series is rebased to its own long-run mean,
so a rice market in Bihar and a rice market in Kerala become comparable. Then
we average the index by calendar month. Deviation from 100 = the seasonal
premium in that month.

Also computes food price VOLATILITY, which matters as much as level: a poor
household can plan around expensive food, but not around unpredictable food.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

from build_sql import ENGINE_URL

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"

MONTHS = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}

pd.set_option("display.width", 200)


def bar(v: float, scale: float = 1.5) -> str:
    """Tiny ASCII deviation bar centred on zero."""
    n = int(abs(v) * scale)
    return ("+" * n).rjust(12) if v >= 0 else ("-" * n).rjust(12)


def main() -> None:
    engine = create_engine(ENGINE_URL)

    q = """
    SELECT iso3, country_name, commodity, commodity_category,
           [year], month_num, price_index
    FROM dbo.vw_price_seasonality
    WHERE [year] >= 2005
      AND commodity_category IN ('cereals and tubers','pulses and nuts','vegetables and fruits')
    """
    df = pd.read_sql(q, engine)
    print(f"loaded {len(df):,} rebased price observations\n")

    # ---------------------------------------------------------------
    # 1. India monthly seasonal profile
    # ---------------------------------------------------------------
    ind = df[df.iso3 == "IND"]
    print("=" * 84)
    print(f"INDIA - seasonal food price profile  ({len(ind):,} observations, 2005-2026)")
    print("=" * 84)
    prof = (
        ind.groupby("month_num")["price_index"]
        .agg(["mean", "count"])
        .assign(deviation=lambda x: x["mean"] - 100)
    )
    print(f"{'month':<7}{'index':>8}{'vs avg':>9}{'obs':>9}   deviation")
    for m, r in prof.iterrows():
        print(f"{MONTHS[m]:<7}{r['mean']:>8.2f}{r['deviation']:>+9.2f}{int(r['count']):>9,}   {bar(r['deviation'])}")

    peak = prof["deviation"].idxmax()
    trough = prof["deviation"].idxmin()
    print(f"\n  PEAK  : {MONTHS[peak]}  ({prof.loc[peak,'deviation']:+.2f}%)")
    print(f"  TROUGH: {MONTHS[trough]}  ({prof.loc[trough,'deviation']:+.2f}%)")
    print(f"  swing : {prof['deviation'].max() - prof['deviation'].min():.2f} pp")
    print("\n  India's crop calendar for context:")
    print("    Kharif (monsoon) sown Jun-Jul, harvested Oct-Nov")
    print("    Rabi   (winter)  sown Oct-Dec, harvested Mar-Apr")
    print("    -> the lean season is the run-up to the Kharif harvest")

    # ---------------------------------------------------------------
    # 2. By commodity group within India
    # ---------------------------------------------------------------
    print("\n" + "=" * 84)
    print("INDIA - seasonal swing by commodity category")
    print("=" * 84)
    cat = (
        ind.groupby(["commodity_category", "month_num"])["price_index"].mean().unstack()
    )
    cat.columns = [MONTHS[c] for c in cat.columns]
    print((cat - 100).round(1).to_string())

    # ---------------------------------------------------------------
    # 3. Cross-country comparison
    # ---------------------------------------------------------------
    print("\n" + "=" * 84)
    print("SEASONAL SWING BY COUNTRY (max month - min month, pp of own average)")
    print("=" * 84)
    swing = (
        df.groupby(["country_name", "month_num"])["price_index"].mean()
        .unstack()
        .assign(swing=lambda x: x.max(axis=1) - x.min(axis=1))
        .sort_values("swing", ascending=False)
    )
    for country, r in swing.iterrows():
        worst = MONTHS[int(r[[c for c in r.index if c != "swing"]].idxmax())]
        print(f"  {country:<14} swing={r['swing']:>5.1f} pp   worst month = {worst}")

    # ---------------------------------------------------------------
    # 4. Volatility - unpredictability, not just expense
    # ---------------------------------------------------------------
    print("\n" + "=" * 84)
    print("PRICE VOLATILITY by country (SD of the rebased index; higher = less predictable)")
    print("=" * 84)
    vol = df.groupby("country_name")["price_index"].std().sort_values(ascending=False)
    for c, v in vol.items():
        print(f"  {c:<14} {v:>6.1f}")

    # ---------------------------------------------------------------
    # 5. India's most seasonal individual commodities
    # ---------------------------------------------------------------
    print("\n" + "=" * 84)
    print("INDIA - the 12 most seasonally volatile commodities")
    print("=" * 84)
    comm = (
        ind.groupby(["commodity", "month_num"])["price_index"].mean().unstack()
    )
    comm = comm[comm.notna().sum(axis=1) == 12]
    comm["swing"] = comm.max(axis=1) - comm.min(axis=1)
    top = comm.nlargest(12, "swing")
    for name, r in top.iterrows():
        worst = MONTHS[int(r.drop("swing").idxmax())]
        best = MONTHS[int(r.drop("swing").idxmin())]
        print(f"  {name:<34} swing={r['swing']:>5.1f} pp   dearest={worst}  cheapest={best}")

    prof.to_csv(TABLES / "india_seasonality.csv")
    swing.to_csv(TABLES / "seasonality_by_country.csv")
    top.to_csv(TABLES / "india_commodity_seasonality.csv")
    print(f"\nsaved -> {TABLES / 'india_seasonality.csv'}")


if __name__ == "__main__":
    main()
