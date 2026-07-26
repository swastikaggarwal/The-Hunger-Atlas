"""
Ingest: World Food Programme (WFP)
-----------------------------------
Two very different WFP products:

1. HungerMap LIVE  - https://api.hungermapdata.org/v1/foodsecurity/country
   Near-real-time modelled estimate of how many people currently have
   insufficient food consumption, per country. Answers "how many people are
   hungry right now". NOTE: dataType flags whether a value is SURVEY-based
   (measured) or PREDICTION (modelled) - we keep that flag, it matters.

2. WFP food prices via HDX - https://data.humdata.org/dataset/wfp-food-prices-for-<country>
   Monthly retail prices per commodity per market. This is the ONLY source in
   the project with within-year granularity, so it is what powers the
   seasonality question ("which seasons hit hardest").
   Licence: CC BY-IGO

Writes:
    data/raw/wfp/hungermap_country_raw.json
    data/interim/hungermap_live.csv
    data/raw/wfp/wfp_food_prices_<iso3>.csv
    data/interim/wfp_food_prices.csv
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "wfp"
INTERIM = ROOT / "data" / "interim"

HUNGERMAP = "https://api.hungermapdata.org/v1/foodsecurity/country"
HDX_PKG = "https://data.humdata.org/api/3/action/package_show?id=wfp-food-prices-for-{}"

# India is the focus country; the rest are comparators spanning the different
# "types" of hunger we expect to find (conflict, chronic poverty, inflation).
PRICE_COUNTRIES = {
    "india": "IND",
    "afghanistan": "AFG",
    "nigeria": "NGA",
    "ethiopia": "ETH",
    "yemen": "YEM",
    "bangladesh": "BGD",
    "pakistan": "PAK",
}

session = requests.Session()
session.headers.update({"User-Agent": "hunger-analytics/1.0 (portfolio project)"})


def ingest_hungermap() -> None:
    print("== HungerMap LIVE ==")
    resp = session.get(HUNGERMAP, timeout=90)
    resp.raise_for_status()
    payload = resp.json()

    (RAW / "hungermap_country_raw.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )

    countries = payload["body"]["countries"]
    df = pd.json_normalize(countries)
    df.columns = [c.replace(".", "_") for c in df.columns]

    df.to_csv(INTERIM / "hungermap_live.csv", index=False)
    print(f"  rows      : {len(df)}")
    print(f"  columns   : {list(df.columns)}")
    if "dataType" in df.columns:
        print(f"  dataType  : {df['dataType'].value_counts().to_dict()}")
    print(f"  -> {INTERIM / 'hungermap_live.csv'}\n")


def _price_resource_url(country: str) -> str | None:
    resp = session.get(HDX_PKG.format(country), timeout=90)
    resp.raise_for_status()
    for res in resp.json()["result"]["resources"]:
        name = res["name"].lower()
        if res["format"].upper() == "CSV" and "food prices" in name and "hxl" not in name:
            return res["url"]
    return None


def ingest_food_prices() -> None:
    print("== WFP food prices (HDX) ==")
    frames: list[pd.DataFrame] = []

    for country, iso3 in PRICE_COUNTRIES.items():
        try:
            url = _price_resource_url(country)
            if not url:
                print(f"  !! {country:<12} no CSV resource found")
                continue

            resp = session.get(url, timeout=180)
            resp.raise_for_status()
            path = RAW / f"wfp_food_prices_{iso3}.csv"
            path.write_bytes(resp.content)

            # Row 2 of a WFP price CSV is an HXL tag row (#date, #adm1+name...),
            # not data. Read it, then drop it.
            df = pd.read_csv(path, low_memory=False)
            if len(df) and str(df.iloc[0].get("date", "")).startswith("#"):
                df = df.iloc[1:].reset_index(drop=True)

            df["iso3"] = iso3
            frames.append(df)
            print(
                f"  ok {country:<12} rows={len(df):>7,}  "
                f"{df['date'].min()} -> {df['date'].max()}"
            )
        except Exception as exc:  # noqa: BLE001
            print(f"  !! {country:<12} FAILED: {type(exc).__name__}: {exc}")

    if not frames:
        print("  no price data retrieved")
        return

    allp = pd.concat(frames, ignore_index=True)
    allp.to_csv(INTERIM / "wfp_food_prices.csv", index=False)
    print(f"\n  combined rows: {len(allp):,}")
    print(f"  columns      : {list(allp.columns)}")
    print(f"  -> {INTERIM / 'wfp_food_prices.csv'}")


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)
    ingest_hungermap()
    ingest_food_prices()


if __name__ == "__main__":
    main()
