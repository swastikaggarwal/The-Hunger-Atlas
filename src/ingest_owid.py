"""
Ingest: Our World in Data (OWID) grapher exports
------------------------------------------------
Source : https://ourworldindata.org/grapher/<slug>.csv
Licence: CC BY 4.0

OWID is a *republisher*, not a primary source. Each series below is traceable
to its origin, recorded in PROVENANCE so the findings report can cite properly:

  global-hunger-index ................ Welthungerhilfe & Concern Worldwide (GHI)
  number-undernourished .............. FAO, SOFI report
  prevalence-of-undernourishment ..... FAO, SDG indicator 2.1.1
  cost-healthy-diet .................. FAO/World Bank, CoAHD
  food-supply-kcal ................... FAO Food Balance Sheets
  daily-per-capita-protein-supply .... FAO Food Balance Sheets
  daily-per-capita-fat-supply ........ FAO Food Balance Sheets
  deaths-in-armed-conflicts-by-country UCDP Georeferenced Event Dataset
  number-of-deaths-from-natural-... .. EM-DAT (CRED, UCLouvain)
  share-of-population-with-severe-... FAO FIES

Writes:
    data/raw/owid/<slug>.csv        verbatim download (audit trail)
    data/interim/owid_long.csv      tidy long format
    data/raw/owid/PROVENANCE.csv    source citations
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "owid"
INTERIM = ROOT / "data" / "interim"

BASE = "https://ourworldindata.org/grapher"

# slug -> {original OWID column name: our short name}
SOURCES: dict[str, dict[str, str]] = {
    "global-hunger-index": {
        "Global Hunger Index": "ghi_score",
    },
    "number-undernourished": {
        "Number of people who are undernourished": "undernourished_people",
    },
    "prevalence-of-undernourishment": {
        "2.1.1 prevalence of undernourishment - Value (percent)": "pou_fao_pct",
    },
    "cost-healthy-diet": {
        "Cost of a healthy diet": "cost_healthy_diet_ppp_per_day",
    },
    "food-supply-kcal": {
        "Daily calorie supply per person": "kcal_per_capita_day",
    },
    "daily-per-capita-protein-supply": {
        "Daily protein supply": "protein_g_per_capita_day",
    },
    "daily-per-capita-fat-supply": {
        "Daily fat supply": "fat_g_per_capita_day",
    },
    "deaths-in-armed-conflicts-by-country": {
        "Deaths in armed conflicts based on where they occurred": "conflict_deaths",
    },
    "number-of-deaths-from-natural-disasters": {
        "Droughts": "disaster_deaths_drought",
        "Floods": "disaster_deaths_flood",
        "Storms": "disaster_deaths_storm",
        "Extreme temperatures": "disaster_deaths_extreme_temp",
        "All disasters": "disaster_deaths_all",
    },
    "share-of-population-with-severe-food-insecurity": {
        "Prevalence of severe food insecurity in the total population": "fies_severe_pct",
    },
}

PROVENANCE = {
    "global-hunger-index": "Welthungerhilfe & Concern Worldwide - Global Hunger Index",
    "number-undernourished": "FAO - State of Food Security and Nutrition in the World (SOFI)",
    "prevalence-of-undernourishment": "FAO - SDG indicator 2.1.1",
    "cost-healthy-diet": "FAO / World Bank - Cost and Affordability of a Healthy Diet",
    "food-supply-kcal": "FAO - Food Balance Sheets",
    "daily-per-capita-protein-supply": "FAO - Food Balance Sheets",
    "daily-per-capita-fat-supply": "FAO - Food Balance Sheets",
    "deaths-in-armed-conflicts-by-country": "UCDP - Georeferenced Event Dataset",
    "number-of-deaths-from-natural-disasters": "EM-DAT, CRED / UCLouvain",
    "share-of-population-with-severe-food-insecurity": "FAO - Food Insecurity Experience Scale (FIES)",
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "hunger-analytics/1.0 (portfolio project)"})

    frames: list[pd.DataFrame] = []

    for slug, colmap in SOURCES.items():
        url = f"{BASE}/{slug}.csv?csvType=full"
        try:
            resp = session.get(url, timeout=120)
            resp.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            print(f"  !! {slug:<48} FAILED: {exc}")
            continue

        path = RAW / f"{slug}.csv"
        path.write_bytes(resp.content)
        df = pd.read_csv(path)

        missing = [c for c in colmap if c not in df.columns]
        if missing:
            print(f"  !! {slug:<48} missing columns: {missing}")
            print(f"     available: {list(df.columns)}")

        keep = {c: n for c, n in colmap.items() if c in df.columns}
        if not keep:
            continue

        sub = df[["Entity", "Code", "Year"] + list(keep)].rename(columns=keep)
        tidy = sub.melt(
            id_vars=["Entity", "Code", "Year"],
            var_name="indicator",
            value_name="value",
        ).rename(columns={"Entity": "country_name", "Code": "iso3", "Year": "year"})

        tidy["source_slug"] = slug
        tidy = tidy.dropna(subset=["value"])
        frames.append(tidy)

        names = ", ".join(keep.values())
        print(f"  ok {slug:<48} rows={len(tidy):>7,}  [{names}]")
        time.sleep(0.4)

    if not frames:
        raise SystemExit("No OWID series fetched - check network.")

    long_df = pd.concat(frames, ignore_index=True)

    # OWID uses OWID_* pseudo-codes for regions/aggregates and blanks for
    # continents. Keep only real 3-letter ISO country codes for the panel;
    # aggregates are recomputed ourselves later so the maths is auditable.
    long_df["iso3"] = long_df["iso3"].astype(str)
    is_country = long_df["iso3"].str.fullmatch(r"[A-Z]{3}")
    aggregates = long_df[~is_country]
    long_df = long_df[is_country]

    long_df.to_csv(INTERIM / "owid_long.csv", index=False)
    aggregates.to_csv(INTERIM / "owid_aggregates_dropped.csv", index=False)

    pd.DataFrame(
        [{"slug": k, "primary_source": v, "republisher": "Our World in Data"} for k, v in PROVENANCE.items()]
    ).to_csv(RAW / "PROVENANCE.csv", index=False)

    print(f"\nWrote {INTERIM / 'owid_long.csv'}")
    print(f"  rows      : {len(long_df):,}")
    print(f"  indicators: {long_df['indicator'].nunique()}")
    print(f"  countries : {long_df['iso3'].nunique()}")
    print(f"  years     : {long_df['year'].min()}-{long_df['year'].max()}")
    print(f"  (dropped {len(aggregates):,} non-country/aggregate rows -> owid_aggregates_dropped.csv)")


if __name__ == "__main__":
    main()
