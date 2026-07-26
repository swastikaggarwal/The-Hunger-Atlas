"""
Ingest: World Bank Open Data (World Development Indicators)
----------------------------------------------------------
Source : https://api.worldbank.org/v2/  (official, no API key required)
Licence: CC BY 4.0
Docs   : https://datahelpdesk.worldbank.org/knowledgebase/articles/889392

Pulls a country-year panel of hunger, nutrition, and driver indicators for
every country + aggregate, 2000-present, and writes:
    data/raw/worldbank/<INDICATOR>.csv      one file per indicator (audit trail)
    data/interim/worldbank_long.csv         tidy long format
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "worldbank"
INTERIM = ROOT / "data" / "interim"

BASE = "https://api.worldbank.org/v2"
START_YEAR, END_YEAR = 2000, 2025

# indicator code -> short analysis-friendly name
INDICATORS: dict[str, str] = {
    # --- hunger / food security outcomes (the "what") ---
    "SN.ITK.DEFC.ZS": "undernourishment_pct",
    "SN.ITK.MSFI.ZS": "food_insecure_mod_sev_pct",
    "SN.ITK.SVFI.ZS": "food_insecure_severe_pct",
    # --- child nutrition (GHI components) ---
    "SH.STA.STNT.ZS": "stunting_u5_pct",
    "SH.STA.WAST.ZS": "wasting_u5_pct",
    "SH.STA.MALN.ZS": "underweight_u5_pct",
    "SH.DYN.MORT": "under5_mortality_per_1000",
    # --- micronutrient / maternal ---
    "SH.ANM.CHLD.ZS": "anemia_children_pct",
    "SH.ANM.NPRG.ZS": "anemia_women_nonpreg_pct",
    "SH.STA.BRTC.ZS": "births_attended_skilled_pct",
    # --- maternal health deep-dive (added after Step 5 regression showed
    #     low birthweight + maternal anaemia dominate child wasting) ---
    "SH.PRG.ANEM": "anemia_pregnant_pct",
    "SP.ADO.TFRT": "adolescent_fertility_per_1000",
    "SH.STA.MMRT": "maternal_mortality_per_100k",
    "SH.STA.ANVC.ZS": "antenatal_care_pct",
    "SP.M18.2024.FE.ZS": "women_married_by_18_pct",
    "SH.MMR.RISK.ZS": "lifetime_maternal_death_risk_pct",
    "SN.ITK.VITA.ZS": "vitamin_a_supplementation_pct",
    "SE.SEC.ENRR.FE": "female_secondary_enrollment_pct",
    # --- demography (to convert % -> people) ---
    "SP.POP.TOTL": "population_total",
    "SP.POP.0014.TO": "population_0_14",
    "SP.RUR.TOTL.ZS": "rural_population_pct",
    "SP.DYN.TFRT.IN": "fertility_rate",
    # --- economic drivers (the "why") ---
    "NY.GDP.PCAP.PP.KD": "gdp_per_capita_ppp",
    "SI.POV.DDAY": "poverty_215_pct",
    "SI.POV.GINI": "gini_index",
    "FP.CPI.TOTL.ZG": "inflation_cpi_pct",
    "SL.UEM.TOTL.ZS": "unemployment_pct",
    # --- agriculture / food supply ---
    "AG.PRD.FOOD.XD": "food_production_index",
    "AG.LND.AGRI.ZS": "agri_land_pct",
    "NV.AGR.TOTL.ZS": "agri_value_added_pct_gdp",
    # --- enabling environment (WASH, education, health) ---
    "SH.H2O.BASW.ZS": "basic_water_pct",
    "SH.STA.BASS.ZS": "basic_sanitation_pct",
    "SE.ADT.LITR.FE.ZS": "female_literacy_pct",
    "SE.SEC.CUAT.LO.FE.ZS": "female_lower_sec_educ_pct",
    "SH.XPD.CHEX.GD.ZS": "health_expenditure_pct_gdp",
}


def fetch_indicator(code: str, session: requests.Session) -> pd.DataFrame:
    """Fetch all pages of one indicator for all countries."""
    rows: list[dict] = []
    page = 1
    while True:
        resp = session.get(
            f"{BASE}/country/all/indicator/{code}",
            params={
                "format": "json",
                "per_page": 20000,
                "page": page,
                "date": f"{START_YEAR}:{END_YEAR}",
            },
            timeout=90,
        )
        resp.raise_for_status()
        payload = resp.json()

        if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
            break

        meta, data = payload[0], payload[1]
        for rec in data:
            rows.append(
                {
                    "country_name": rec["country"]["value"],
                    "iso3": rec["countryiso3code"],
                    "year": int(rec["date"]),
                    "value": rec["value"],
                }
            )

        if page >= meta["pages"]:
            break
        page += 1

    return pd.DataFrame(rows)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "hunger-analytics/1.0 (portfolio project)"})

    frames: list[pd.DataFrame] = []
    for code, short_name in INDICATORS.items():
        try:
            df = fetch_indicator(code, session)
        except Exception as exc:  # noqa: BLE001 - log and continue, don't kill the run
            print(f"  !! {code:<22} FAILED: {exc}")
            continue

        if df.empty:
            print(f"  !! {code:<22} returned no rows")
            continue

        df.to_csv(RAW / f"{code}.csv", index=False)

        df = df.assign(indicator_code=code, indicator=short_name)
        frames.append(df)

        non_null = int(df["value"].notna().sum())
        print(f"  ok {code:<22} {short_name:<28} rows={len(df):>6}  non-null={non_null:>6}")
        time.sleep(0.3)  # be polite to the API

    if not frames:
        raise SystemExit("No indicators fetched - check network.")

    long_df = pd.concat(frames, ignore_index=True)
    long_df = long_df[long_df["iso3"].str.len() == 3]  # drop blank iso3 rows
    out = INTERIM / "worldbank_long.csv"
    long_df.to_csv(out, index=False)

    print(f"\nWrote {out}")
    print(f"  rows      : {len(long_df):,}")
    print(f"  indicators: {long_df['indicator'].nunique()}")
    print(f"  entities  : {long_df['iso3'].nunique()}")
    print(f"  years     : {long_df['year'].min()}-{long_df['year'].max()}")


if __name__ == "__main__":
    main()
