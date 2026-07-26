"""
Ingest: FAOSTAT Food Security & Nutrition bulk data
----------------------------------------------------
Source : https://bulks-faostat.fao.org/production/Food_Security_Data_E_All_Data_(Normalized).zip
Licence: CC BY 4.0 (FAO)

This is the PRIMARY source behind most hunger statistics - the "Suite of Food
Security Indicators". Going direct to FAO rather than a republisher gives us
indicators nobody else exposes, notably:
  - dietary energy supply adequacy
  - protein supply of animal origin
  - cereal import dependency ratio
  - political stability / rail-line infrastructure (access proxies)
  - food loss percentage

Note FAOSTAT reports many indicators as 3-year moving averages with a year
label like "2020-2022"; we parse those into a midpoint year and keep the raw
label so the smoothing is never hidden from the analysis.

Writes:
    data/raw/fao/Food_Security_Data_E_All_Data_(Normalized).zip
    data/interim/faostat_food_security.csv
"""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "fao"
INTERIM = ROOT / "data" / "interim"

URL = "https://bulks-faostat.fao.org/production/Food_Security_Data_E_All_Data_(Normalized).zip"


def parse_year(label: str) -> float | None:
    """'2020-2022' -> 2021 (midpoint); '2015' -> 2015."""
    s = str(label).strip()
    if re.fullmatch(r"\d{4}", s):
        return float(s)
    m = re.fullmatch(r"(\d{4})-(\d{4})", s)
    if m:
        return (int(m.group(1)) + int(m.group(2))) / 2
    return None


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    INTERIM.mkdir(parents=True, exist_ok=True)

    print("Downloading FAOSTAT food security bulk ...")
    resp = requests.get(
        URL, timeout=300, headers={"User-Agent": "hunger-analytics/1.0 (portfolio project)"}
    )
    resp.raise_for_status()

    zip_path = RAW / "Food_Security_Data_E_All_Data_(Normalized).zip"
    zip_path.write_bytes(resp.content)
    print(f"  {len(resp.content):,} bytes -> {zip_path.name}")

    with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
        names = zf.namelist()
        print(f"  archive contents: {names}")
        target = next(n for n in names if n.lower().endswith(".csv") and "flag" not in n.lower())
        with zf.open(target) as fh:
            df = pd.read_csv(fh, encoding="latin-1", low_memory=False)

    print(f"\n  raw shape : {df.shape}")
    print(f"  columns   : {list(df.columns)}")

    # normalise column names
    df.columns = [c.strip().replace(" ", "_").lower() for c in df.columns]

    year_col = "year" if "year" in df.columns else "year_code"
    df["year_label"] = df[year_col].astype(str)
    df["year"] = df["year_label"].map(parse_year)

    area_col = "area" if "area" in df.columns else "areaname"
    item_col = "item" if "item" in df.columns else "itemname"

    keep = [c for c in [area_col, "area_code_(m49)", item_col, "element", "unit", "value", "flag", "year", "year_label"] if c in df.columns]
    out = df[keep].rename(columns={area_col: "area", item_col: "item"})
    out = out.dropna(subset=["value"])

    out.to_csv(INTERIM / "faostat_food_security.csv", index=False)

    print(f"\nWrote {INTERIM / 'faostat_food_security.csv'}")
    print(f"  rows      : {len(out):,}")
    print(f"  areas     : {out['area'].nunique()}")
    print(f"  indicators: {out['item'].nunique()}")
    print(f"  years     : {out['year'].min():.0f}-{out['year'].max():.0f}")
    print("\n  Sample of available FAO indicators:")
    for item in sorted(out["item"].unique())[:35]:
        print(f"    - {item}")
    print(f"    ... and {out['item'].nunique() - 35} more")


if __name__ == "__main__":
    main()
