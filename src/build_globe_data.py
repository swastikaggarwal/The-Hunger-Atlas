"""
Step 8a - build the payload for the interactive globe
======================================================
Produces ONE compact JSON holding both geometry and country facts, so the
globe page is fully self-contained (no external requests at all).

Geometry: Natural Earth 110m admin-0 countries (public domain), simplified by
  - dropping polygon rings smaller than a minimum area
  - rounding coordinates to 2 decimals (~1 km, far finer than a globe needs)

Facts: latest available value per indicator per country, from master_panel.csv,
plus the model residual and cluster assignment from the Step 5 analyses.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"
RAW = ROOT / "data" / "raw" / "geo"

GEO_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/"
    "geojson/ne_110m_admin_0_countries.geojson"
)

# indicators surfaced in the country panel, in display order
PANEL = [
    ("wasting_u5_pct", "Child wasting", "%", True),
    ("stunting_u5_pct", "Child stunting", "%", True),
    ("undernourishment_pct", "Undernourishment", "%", True),
    ("anemia_children_pct", "Children anaemic", "%", True),
    ("anemia_women_nonpreg_pct", "Women anaemic", "%", True),
    ("low_birthweight_pct", "Low birthweight", "%", True),
    ("under5_mortality_per_1000", "Under-5 mortality", "per 1,000", True),
    ("obesity_adult_pct", "Adult obesity", "%", True),
    ("gdp_per_capita_ppp", "GDP per capita", "PPP $", False),
    ("poverty_215_pct", "Poverty ($2.15/day)", "%", True),
    ("basic_sanitation_pct", "Sanitation access", "%", False),
    ("female_literacy_pct", "Female literacy", "%", False),
    ("calorie_surplus_kcal", "Calorie surplus", "kcal/day", False),
    ("cereal_share_of_energy_pct", "Energy from cereals", "%", True),
    ("food_production_index", "Food production index", "2015=100", False),
    ("fi_gender_gap_pp", "Gender gap in hunger", "pp", True),
    ("conflict_deaths_per_100k", "Conflict deaths", "per 100k", True),
    ("population_total", "Population", "people", False),
    ("wasted_children_millions", "Wasted children", "million", True),
    ("stunted_children_millions", "Stunted children", "million", True),
    ("anemic_women_millions", "Anaemic women", "million", True),
    ("undernourished_people_calc", "Undernourished people", "people", True),
]

MIN_RING_AREA = 0.55   # square degrees; drops specks that are invisible on a globe
PRECISION = 2


def ring_area(ring: list) -> float:
    """Shoelace area in square degrees - only used for relative size filtering."""
    a = 0.0
    for i in range(len(ring) - 1):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[i + 1][0], ring[i + 1][1]
        a += x1 * y2 - x2 * y1
    return abs(a) / 2


def simplify(geom: dict) -> list:
    """GeoJSON geometry -> list of rings, filtered and rounded."""
    if geom is None:
        return []
    t = geom.get("type")
    polys = []
    if t == "Polygon":
        polys = [geom["coordinates"]]
    elif t == "MultiPolygon":
        polys = geom["coordinates"]
    else:
        return []

    out = []
    for poly in polys:
        if not poly:
            continue
        outer = poly[0]  # ignore holes - invisible at globe scale
        if len(outer) < 4 or ring_area(outer) < MIN_RING_AREA:
            continue
        out.append([[round(p[0], PRECISION), round(p[1], PRECISION)] for p in outer])
    return out


def build_dashboard_data() -> dict:
    """Series for the global dashboard section (charts, not prose)."""
    d: dict = {}

    # 1. world undernourishment trend + the 2017 reversal
    t = pd.read_csv(TABLES / "q1_world_undernourished_trend.csv")
    d["world_trend"] = [[int(r.year), round(float(r.undernourished_millions), 1)]
                        for _, r in t.iterrows()]

    # 2. the paradox scatter: calorie surplus vs child wasting
    panel = pd.read_csv(PROCESSED / "master_panel.csv")
    panel = panel[panel.region.notna()]
    sc = (panel[panel.wasting_u5_pct.notna() & panel.calorie_surplus_kcal.notna()]
          .sort_values("year").groupby("iso3").tail(1))
    d["paradox"] = [
        {"iso3": r.iso3, "n": r.country_name,
         "x": round(float(r.calorie_surplus_kcal), 0),
         "y": round(float(r.wasting_u5_pct), 1),
         "p": round(float(r.population_total) / 1e6, 1) if pd.notna(r.population_total) else None}
        for _, r in sc.iterrows()
    ]

    # 3. regression coefficients - stunting vs wasting side by side
    reg = pd.read_csv(TABLES / "regression_results.csv")
    m1 = reg[reg.model.str.startswith("M1")]
    nice = {
        "log_gdp": "GDP per capita",
        "basic_sanitation_pct": "Sanitation",
        "low_birthweight_pct": "Low birthweight",
        "rural_population_pct": "Rural population",
    }
    d["drivers"] = [
        {
            "k": nice.get(p, p),
            "wasting": float(m1[(m1.target == "wasting_u5_pct") & (m1.predictor == p)].std_coef.iloc[0]),
            "stunting": float(m1[(m1.target == "stunting_u5_pct") & (m1.predictor == p)].std_coef.iloc[0]),
            "wp": float(m1[(m1.target == "wasting_u5_pct") & (m1.predictor == p)].p_value.iloc[0]),
            "sp": float(m1[(m1.target == "stunting_u5_pct") & (m1.predictor == p)].p_value.iloc[0]),
        }
        for p in nice
        if len(m1[(m1.target == "wasting_u5_pct") & (m1.predictor == p)])
    ]

    # 4. seasonality by country x category, computed straight from the raw WFP
    #    file rather than the SQL view - keeps the build reproducible whether or
    #    not SQL Express happens to be running.
    cache = TABLES / "seasonality_full.csv"
    if cache.exists():
        s = pd.read_csv(cache)
    else:
        print("    computing seasonality from raw WFP prices ...")
        p = pd.read_csv(ROOT / "data" / "interim" / "wfp_food_prices.csv", low_memory=False)
        p["date"] = pd.to_datetime(p["date"], errors="coerce")
        p["usdprice"] = pd.to_numeric(p["usdprice"], errors="coerce")
        p = p[
            p["date"].notna() & (p["date"] >= "2005-01-01")
            & p["usdprice"].notna() & (p["usdprice"] > 0)
            & p["category"].isin(["cereals and tubers", "pulses and nuts", "vegetables and fruits"])
        ].copy()

        # rebase each (market, commodity) series to its own long-run mean, so a
        # rice market in Bihar and one in Kerala become directly comparable
        key = ["iso3", "market_id", "commodity_id"]
        p["idx"] = p["usdprice"] / p.groupby(key)["usdprice"].transform("mean") * 100
        p["month_num"] = p["date"].dt.month

        iso2name = {
            "IND": "India", "AFG": "Afghanistan", "NGA": "Nigeria", "ETH": "Ethiopia",
            "YEM": "Yemen", "BGD": "Bangladesh", "PAK": "Pakistan",
        }
        p["country_name"] = p["iso3"].map(iso2name).fillna(p["iso3"])
        s = (p.groupby(["country_name", "category", "month_num"])["idx"]
               .mean().reset_index().rename(columns={"category": "commodity_category"}))
        s.to_csv(cache, index=False)
        print(f"      {len(s)} country-category-month rows")

    seas: dict = {}
    for (cn, cat), g in s.groupby(["country_name", "commodity_category"]):
        g = g.sort_values("month_num")
        if len(g) == 12:
            seas.setdefault(cn, {})[cat] = [round(float(v) - 100, 2) for v in g["idx"]]
    d["seasonality"] = seas

    # 5. over- vs under-performer comparison (the anaemia finding)
    op = pd.read_csv(TABLES / "overperformer_characteristics.csv")
    nice2 = {
        "anemia_women_nonpreg_pct": "Women anaemic",
        "anemia_pregnant_pct": "Pregnant women anaemic",
        "antenatal_care_pct": "Antenatal care",
        "female_literacy_pct": "Female literacy",
        "exclusive_breastfeeding_pct": "Exclusively breastfed",
        "poverty_215_pct": "Poverty rate",
        "women_married_by_18_pct": "Married before 18",
        "animal_protein_share_pct": "Animal protein share",
    }
    d["performers"] = [
        {"k": nice2[r.characteristic], "over": float(r.over_performers),
         "under": float(r.under_performers), "p": float(r.p_value)}
        for _, r in op.iterrows() if r.characteristic in nice2
    ]

    # 6. absolute burden
    ab = pd.read_csv(TABLES / "absolute_burden.csv")
    d["burden"] = [{"n": r.country_name, "v": float(r.wasted_children_millions),
                    "s": float(r.share_of_global_pct)} for _, r in ab.head(10).iterrows()]

    # 7. India's own trajectory
    tr = pd.read_csv(TABLES / "india_trajectory.csv")
    d["india_traj"] = [
        {"y": int(r.year),
         "w": None if pd.isna(r.wasting_u5_pct) else float(r.wasting_u5_pct),
         "s": None if pd.isna(r.stunting_u5_pct) else float(r.stunting_u5_pct),
         "g": None if pd.isna(r.gdp_per_capita_ppp) else float(r.gdp_per_capita_ppp)}
        for _, r in tr.iterrows()
    ]
    return d


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)

    cache = RAW / "ne_110m_countries.geojson"
    if cache.exists():
        print("using cached geometry")
        gj = json.loads(cache.read_text(encoding="utf-8"))
    else:
        print("downloading Natural Earth 110m countries ...")
        r = requests.get(GEO_URL, timeout=300,
                         headers={"User-Agent": "hunger-analytics/1.0"})
        r.raise_for_status()
        cache.write_bytes(r.content)
        gj = r.json()
        print(f"  {len(r.content):,} bytes")

    # ---------------- geometry ----------------
    shapes: dict[str, list] = {}
    names: dict[str, str] = {}
    for feat in gj["features"]:
        p = feat["properties"]
        iso = p.get("ISO_A3") or p.get("ADM0_A3") or ""
        if not iso or iso == "-99":
            iso = p.get("ADM0_A3", "")
        if not iso or len(iso) != 3:
            continue
        rings = simplify(feat.get("geometry"))
        if not rings:
            continue
        shapes[iso] = rings
        names[iso] = p.get("NAME_LONG") or p.get("NAME") or iso

    print(f"  geometry for {len(shapes)} countries, "
          f"{sum(len(r) for rr in shapes.values() for r in rr):,} points")

    # ---------------- facts ----------------
    panel = pd.read_csv(PROCESSED / "master_panel.csv")
    panel = panel[panel.region.notna()]

    facts: dict[str, dict] = {}
    for iso3, grp in panel.groupby("iso3"):
        grp = grp.sort_values("year")
        # .strip() again here as a belt-and-braces: World Bank region names
        # arrive with inconsistent trailing whitespace, which silently breaks
        # any grouping done on the raw string.
        def _last(col):
            s = grp[col].dropna()
            return str(s.iloc[-1]).strip() if len(s) else None

        rec: dict = {
            "name": _last("country_name") or iso3,
            "region": _last("region"),
            "income": _last("income_group"),
            "ind": {},
            "series": {},
        }
        for code, label, unit, worse in PANEL:
            if code not in grp.columns:
                continue
            s_cols = ["year", code]
            age_col = f"{code}_age_yrs"
            if age_col in grp.columns:
                s_cols.append(age_col)
            s = grp[s_cols].dropna(subset=[code])
            if s.empty:
                continue
            last = s.iloc[-1]

            # Report the year the value was MEASURED, not the panel row's year.
            # Carried-forward survey values otherwise display a year in which no
            # survey happened, which contradicts the freshness chip beside them.
            year = int(last["year"])
            age = last[age_col] if age_col in s.columns and pd.notna(last.get(age_col)) else 0
            rec["ind"][code] = {
                "v": round(float(last[code]), 3),
                "y": year - int(age),
                "l": label,
                "u": unit,
                "w": worse,
            }
        # Trend series for the headline measures.
        # For survey-based indicators keep ONLY real measurement years
        # (age_yrs == 0). Carried-forward values would draw a flat run of
        # points that were never measured, which contradicts the chart's own
        # "survey years only" label.
        for code in ("wasting_u5_pct", "stunting_u5_pct", "undernourishment_pct"):
            if code not in grp.columns:
                continue
            age_col = f"{code}_age_yrs"
            s = grp[["year", code] + ([age_col] if age_col in grp.columns else [])].dropna(subset=[code])
            if age_col in s.columns:
                s = s[s[age_col].fillna(0) == 0]
            if len(s) > 1:
                rec["series"][code] = [[int(y), round(float(v), 2)]
                                       for y, v in zip(s.year, s[code])]
        # survey freshness for wasting
        if "wasting_u5_pct_age_yrs" in grp.columns:
            a = grp["wasting_u5_pct_age_yrs"].dropna()
            if len(a):
                rec["age"] = int(a.iloc[-1])
        facts[iso3] = rec

    # ---------------- model outputs ----------------
    resid = pd.read_csv(TABLES / "wasting_residuals.csv")
    for _, r in resid.iterrows():
        if r.iso3 in facts:
            facts[r.iso3]["resid"] = round(float(r.residual), 2)
            facts[r.iso3]["pred"] = round(float(r.predicted_wasting), 2)

    try:
        clus = pd.read_csv(TABLES / "cluster_assignments.csv")
        CLUSTER_NAMES = {
            0: "Post-transition — low hunger, rising obesity",
            1: "Chronic poverty — deep stunting, weak services",
            2: "Conflict collapse — acute crisis",
            3: "Enough food, wrong food — calories adequate, nutrition poor",
        }
        for _, r in clus.iterrows():
            if r.iso3 in facts:
                facts[r.iso3]["cluster"] = int(r.cluster)
                facts[r.iso3]["cluster_name"] = CLUSTER_NAMES.get(int(r.cluster), "")
    except FileNotFoundError:
        print("  (no cluster file)")

    # world medians, for the comparison column
    medians = {}
    for code, *_ in PANEL:
        vals = [f["ind"][code]["v"] for f in facts.values() if code in f["ind"]]
        if len(vals) >= 30:
            medians[code] = round(float(pd.Series(vals).median()), 2)

    # regional medians, so a country can be benchmarked against its neighbours
    # rather than only against a world median that mixes Norway with Niger
    region_med: dict[str, dict[str, float]] = {}
    for code, *_ in PANEL:
        for reg in {f["region"] for f in facts.values() if f.get("region")}:
            vals = [f["ind"][code]["v"] for f in facts.values()
                    if f.get("region") == reg and code in f["ind"]]
            if len(vals) >= 5:
                region_med.setdefault(reg, {})[code] = round(float(pd.Series(vals).median()), 2)

    payload = {
        "shapes": shapes,
        "geo_names": names,
        "facts": facts,
        "medians": medians,
        "region_medians": region_med,
        "panel_order": [p[0] for p in PANEL],
        "dash": build_dashboard_data(),
    }

    out = PROCESSED / "globe_data.json"
    out.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    size = out.stat().st_size
    print(f"\nwrote {out}")
    print(f"  {size:,} bytes ({size / 1024 / 1024:.2f} MB)")
    print(f"  countries with geometry: {len(shapes)}")
    print(f"  countries with facts   : {len(facts)}")
    print(f"  joined (both)          : {len(set(shapes) & set(facts))}")
    missing = sorted(set(shapes) - set(facts))
    print(f"  geometry without facts : {len(missing)} {missing[:10]}")


if __name__ == "__main__":
    main()
