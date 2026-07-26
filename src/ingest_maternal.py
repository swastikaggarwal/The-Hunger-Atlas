"""
Step 5b - supplementary ingest: maternal health indicators
===========================================================
WHY THIS EXISTS (analysis-driven data collection):

The Step 5 regression showed that once income is controlled for, the dominant
predictors of child WASTING are low birthweight (std_coef +1.65, p<.001) and
maternal anaemia (+1.36, p<.001) - not GDP, not sanitation, not food production.

That points at maternal nutrition as the causal channel. So we go back to the
source for indicators that test it directly: adolescent pregnancy, antenatal
care, child marriage, maternal anaemia and mortality.

This is the right order of operations - let the analysis tell you what data
you still need, rather than hoarding indicators up front.

Appends to data/interim/worldbank_long.csv.
"""

from __future__ import annotations

import time

import pandas as pd
import requests

from ingest_worldbank import INDICATORS, INTERIM, RAW, fetch_indicator

NEW_CODES = [
    "SH.PRG.ANEM",
    "SP.ADO.TFRT",
    "SH.STA.MMRT",
    "SH.STA.ANVC.ZS",
    "SP.M18.2024.FE.ZS",
    "SH.MMR.RISK.ZS",
    "SN.ITK.VITA.ZS",
    "SE.SEC.ENRR.FE",
]


def main() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": "hunger-analytics/1.0 (portfolio project)"})

    existing = pd.read_csv(INTERIM / "worldbank_long.csv")
    already = set(existing["indicator_code"].unique())
    print(f"existing panel: {len(existing):,} rows, {len(already)} indicators\n")

    frames = []
    for code in NEW_CODES:
        if code in already:
            print(f"  -- {code:<22} already present, skipping")
            continue

        short = INDICATORS[code]
        for attempt in (1, 2):
            try:
                df = fetch_indicator(code, session)
                break
            except Exception as exc:  # noqa: BLE001
                if attempt == 2:
                    print(f"  !! {code:<22} FAILED: {exc}")
                    df = pd.DataFrame()
                else:
                    print(f"  .. {code:<22} retry after {type(exc).__name__}")
                    time.sleep(3)

        if df.empty:
            continue

        df.to_csv(RAW / f"{code}.csv", index=False)
        df = df.assign(indicator_code=code, indicator=short)
        frames.append(df)
        print(f"  ok {code:<22} {short:<34} non-null={int(df['value'].notna().sum()):>6}")
        time.sleep(0.4)

    if not frames:
        print("\nnothing new added")
        return

    new = pd.concat(frames, ignore_index=True)
    out = pd.concat([existing, new[existing.columns]], ignore_index=True)
    out = out[out["iso3"].astype(str).str.len() == 3]
    out.to_csv(INTERIM / "worldbank_long.csv", index=False)

    print(f"\npanel now: {len(out):,} rows, {out['indicator'].nunique()} indicators")
    print(f"-> {INTERIM / 'worldbank_long.csv'}")


if __name__ == "__main__":
    main()
