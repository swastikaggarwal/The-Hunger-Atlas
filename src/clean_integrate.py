"""
Step 3 - Clean & integrate all sources into one analysis-ready panel
=====================================================================

Inputs   : data/interim/{worldbank_long, owid_long, faostat_food_security}.csv
Outputs  : data/processed/master_panel.csv      iso3 x year x ~60 indicators
           data/processed/country_dim.csv       country reference dimension
           data/processed/aggregates_panel.csv  World/region rows, kept separate
           outputs/tables/dq_report.csv         per-indicator quality report
           outputs/tables/unmatched_areas.csv   join failures, reported not hidden

Design decisions (all defensible in an interview):
  1. Join on iso3 only. Country NAMES differ across sources and are never a key.
  2. Aggregates ("World", "South Asia") are split into their own table so they
     can never contaminate a country ranking.
  3. Panel restricted to 2000-2025. 2026 is partial-year and is dropped.
  4. Survey-based indicators are carried forward with an explicit age column;
     nothing is interpolated, so no value in this panel was ever invented.
  5. Join failures are written to disk rather than silently dropped.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pycountry
import requests

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"

YEAR_MIN, YEAR_MAX = 2000, 2025

# FAOSTAT items worth keeping: chosen because they are NOT available from the
# World Bank or OWID, and each answers a specific analytical question.
FAO_ITEMS: dict[str, str] = {
    # --- calorie accounting: lets us compute a true deficit, not just supply ---
    "Minimum dietary energy requirement (kcal/cap/day)": "min_energy_req_kcal",
    "Average dietary energy requirement (kcal/cap/day)": "avg_energy_req_kcal",
    "Dietary energy supply used in the estimation of the prevalence of undernourishment (kcal/cap/day)": "des_kcal",
    "Average dietary energy supply adequacy (percent) (3-year average)": "des_adequacy_pct",
    # --- DISTRIBUTION, not production: the core of the India thesis ---
    "Coefficient of variation of habitual caloric consumption distribution (real number)": "caloric_consumption_cv",
    "Incidence of caloric losses at retail distribution level (percent)": "caloric_loss_retail_pct",
    "Per capita food supply variability (kcal/cap/day)": "food_supply_variability",
    # --- diet QUALITY, not quantity ---
    "Share of dietary energy supply derived from cereals, roots and tubers (percent) (3-year average)": "cereal_share_of_energy_pct",
    "Average supply of protein of animal origin (g/cap/day) (3-year average)": "animal_protein_g",
    "Average protein supply (g/cap/day) (3-year average)": "total_protein_g_fao",
    # --- gender gap (available nowhere else) ---
    "Prevalence of moderate or severe food insecurity in the female adult population (percent) (3-year average)": "fi_female_pct",
    "Prevalence of moderate or severe food insecurity in the male adult population (percent) (3-year average)": "fi_male_pct",
    # --- the AGE question: earliest life stages ---
    "Prevalence of exclusive breastfeeding among infants 0-5 months of age (percent)": "exclusive_breastfeeding_pct",
    "Prevalence of low birthweight (percent)": "low_birthweight_pct",
    # --- double burden of malnutrition ---
    "Prevalence of obesity in the adult population (18 years and older) (percent)": "obesity_adult_pct",
    "Percentage of children under 5 years of age who are overweight (modelled estimates) (percent)": "overweight_u5_pct",
    # --- absolute people counts ---
    "Number of people undernourished (million) (3-year average)": "undernourished_millions_fao",
    "Number of children under 5 years affected by wasting (million)": "wasted_children_millions",
    "Number of children under 5 years of age who are stunted (modeled estimates) (million)": "stunted_children_millions",
    "Number of women of reproductive age (15-49 years) affected by anemia (million)": "anemic_women_millions",
    # --- structural vulnerability / access ---
    "Cereal import dependency ratio (percent) (3-year average)": "cereal_import_dependency_pct",
    "Value of food imports in total merchandise exports (percent) (3-year average)": "food_import_burden_pct",
    "Percent of arable land equipped for irrigation (percent) (3-year average)": "irrigation_pct",
    "Rail lines density (total route in km per 100 square km of land area)": "rail_density",
}

# Indicators sourced from periodic household surveys (DHS/MICS/NSS), not annual
# administrative reporting. These get carry-forward + an age flag.
SURVEY_INDICATORS = [
    "stunting_u5_pct",
    "wasting_u5_pct",
    "underweight_u5_pct",
    "anemia_children_pct",
    "anemia_women_nonpreg_pct",
    "poverty_215_pct",
    "gini_index",
    "female_literacy_pct",
    "female_lower_sec_educ_pct",
    "births_attended_skilled_pct",
    "exclusive_breastfeeding_pct",
    "low_birthweight_pct",
    # maternal block (added Step 5b) - all household-survey sourced
    "antenatal_care_pct",
    "women_married_by_18_pct",
    "vitamin_a_supplementation_pct",
]
MAX_CARRY_YEARS = 6  # beyond this, a survey number is too stale to publish

GHI_BANDS = [
    (0, 9.9, "Low"),
    (10, 19.9, "Moderate"),
    (20, 34.9, "Serious"),
    (35, 49.9, "Alarming"),
    (50, 999, "Extremely alarming"),
]


# --------------------------------------------------------------------------
# 1. Country dimension
# --------------------------------------------------------------------------
def build_country_dim() -> pd.DataFrame:
    resp = requests.get(
        "https://api.worldbank.org/v2/country",
        params={"format": "json", "per_page": 400},
        timeout=90,
        headers={"User-Agent": "hunger-analytics/1.0"},
    )
    resp.raise_for_status()
    wb = pd.json_normalize(resp.json()[1])

    dim = wb.rename(
        columns={
            "id": "iso3",
            "iso2Code": "iso2",
            "name": "country_name",
            "region.value": "region",
            "incomeLevel.value": "income_group",
            "capitalCity": "capital",
            "longitude": "lon",
            "latitude": "lat",
        }
    )[["iso3", "iso2", "country_name", "region", "income_group", "capital", "lon", "lat"]]

    # DQ #9: the World Bank API returns some region names with trailing
    # whitespace ('Sub-Saharan Africa ', 'Latin America & Caribbean ') while
    # others have none. Any grouping or join on the raw string silently misses
    # those regions entirely, so strip every text field here.
    for col in ("country_name", "region", "income_group", "capital"):
        before = dim[col].astype(str)
        dim[col] = before.str.strip()
        n = int((before != dim[col]).sum())
        if n:
            print(f"  stripped whitespace from {n} values in '{col}'")

    dim["is_aggregate"] = dim["region"] == "Aggregates"
    dim["lat"] = pd.to_numeric(dim["lat"], errors="coerce")
    dim["lon"] = pd.to_numeric(dim["lon"], errors="coerce")
    return dim


# --------------------------------------------------------------------------
# 2. Source loaders -> wide (iso3, year, indicator columns)
# --------------------------------------------------------------------------
def _pivot(df: pd.DataFrame, label: str) -> pd.DataFrame:
    """Long -> wide, averaging any genuine duplicate (iso3, year, indicator)."""
    df = df.copy()
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"])

    dupes = df.duplicated(subset=["iso3", "year", "indicator"]).sum()
    if dupes:
        print(f"    {label}: collapsed {dupes:,} duplicate (iso3, year, indicator) rows by mean")
    wide = df.pivot_table(index=["iso3", "year"], columns="indicator", values="value", aggfunc="mean")
    wide.columns.name = None
    return wide.reset_index()


def decensor(series: pd.Series) -> tuple[pd.Series, pd.Series]:
    """FAOSTAT publishes small values as '<0.1', '<2.5', '<0.5' - left-censored.

    Dropping them would delete every low-hunger country from the panel, which
    would bias every global comparison. Instead we substitute the threshold as
    an UPPER BOUND and return a flag so the censoring stays auditable and any
    analysis can re-run under a different assumption.
    """
    s = series.astype(str).str.strip()
    censored = s.str.startswith("<")
    numeric = pd.to_numeric(s.str.lstrip("<"), errors="coerce")
    return numeric, censored


def load_worldbank() -> pd.DataFrame:
    df = pd.read_csv(INTERIM / "worldbank_long.csv")
    df = df.dropna(subset=["value"])
    print(f"  world bank : {len(df):,} non-null observations")
    return _pivot(df[["iso3", "year", "indicator", "value"]], "worldbank")


def load_owid() -> pd.DataFrame:
    df = pd.read_csv(INTERIM / "owid_long.csv")
    df = df.dropna(subset=["value"])
    print(f"  owid       : {len(df):,} non-null observations")
    return _pivot(df[["iso3", "year", "indicator", "value"]], "owid")


def load_faostat() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(INTERIM / "faostat_food_security.csv", low_memory=False)
    df = df[df["item"].isin(FAO_ITEMS)].copy()
    print(f"  faostat    : {len(df):,} observations across {df['item'].nunique()} selected indicators")

    df["value"], df["is_censored"] = decensor(df["value"])
    n_cens = int(df["is_censored"].sum())
    print(f"    de-censored {n_cens:,} '<x' values ({n_cens / len(df) * 100:.1f}%) -> kept as upper bound + flagged")

    # FAO ships UN M49 codes ("'004"). ISO 3166-1 numeric == M49 for countries,
    # so pycountry resolves them. Anything that fails to resolve is an FAO
    # region/aggregate (e.g. "Africa" = '002) - reported, not silently dropped.
    m49 = df["area_code_(m49)"].astype(str).str.replace("'", "", regex=False).str.zfill(3)

    lookup: dict[str, str] = {}
    for code in m49.unique():
        try:
            country = pycountry.countries.get(numeric=code)
            if country:
                lookup[code] = country.alpha_3
        except (KeyError, LookupError):
            pass

    df["iso3"] = m49.map(lookup)
    unmatched = (
        df[df["iso3"].isna()][["area", "area_code_(m49)"]]
        .drop_duplicates()
        .assign(source="faostat", reason="no ISO3 for M49 code (regional aggregate or historic entity)")
    )
    print(f"    matched {df['iso3'].notna().sum():,} rows; {len(unmatched)} areas unmatched (aggregates)")

    df = df.dropna(subset=["iso3", "year"])
    df["indicator"] = df["item"].map(FAO_ITEMS)
    df["year"] = df["year"].round().astype(int)

    censored_log = (
        df[df["is_censored"]][["iso3", "year", "indicator", "value"]]
        .rename(columns={"value": "upper_bound"})
        .assign(note="FAOSTAT published this as '<upper_bound'; true value is lower")
    )

    return _pivot(df[["iso3", "year", "indicator", "value"]], "faostat"), unmatched, censored_log


# --------------------------------------------------------------------------
# 3. Derived metrics - where raw data becomes analysis
# --------------------------------------------------------------------------
def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()

    def has(*cols: str) -> bool:
        return all(c in d.columns for c in cols)

    # absolute people, not percentages - the number that communicates
    if has("undernourishment_pct", "population_total"):
        d["undernourished_people_calc"] = d["undernourishment_pct"] / 100 * d["population_total"]
    if has("food_insecure_mod_sev_pct", "population_total"):
        d["food_insecure_people_calc"] = d["food_insecure_mod_sev_pct"] / 100 * d["population_total"]

    # TRUE calorie balance: supply minus what the population actually requires
    if has("des_kcal", "avg_energy_req_kcal"):
        d["calorie_surplus_kcal"] = d["des_kcal"] - d["avg_energy_req_kcal"]
    if has("des_kcal", "min_energy_req_kcal"):
        d["calorie_margin_over_min_kcal"] = d["des_kcal"] - d["min_energy_req_kcal"]

    # diet quality: how much protein is animal-origin (bioavailable)
    if has("animal_protein_g", "total_protein_g_fao"):
        d["animal_protein_share_pct"] = (
            d["animal_protein_g"] / d["total_protein_g_fao"].replace(0, pd.NA) * 100
        )

    # gender gap in food insecurity (positive = women worse off)
    if has("fi_female_pct", "fi_male_pct"):
        d["fi_gender_gap_pp"] = d["fi_female_pct"] - d["fi_male_pct"]

    # double burden: undernutrition and obesity coexisting
    if has("stunting_u5_pct", "obesity_adult_pct"):
        d["double_burden_score"] = d["stunting_u5_pct"] + d["obesity_adult_pct"]

    # shock exposure per capita
    if has("conflict_deaths", "population_total"):
        d["conflict_deaths_per_100k"] = d["conflict_deaths"] / d["population_total"] * 1e5
    if has("disaster_deaths_all", "population_total"):
        d["disaster_deaths_per_100k"] = d["disaster_deaths_all"] / d["population_total"] * 1e5

    # affordability: cost of a healthy diet against the extreme poverty line
    if has("cost_healthy_diet_ppp_per_day"):
        d["healthy_diet_vs_poverty_line"] = d["cost_healthy_diet_ppp_per_day"] / 2.15

    # GHI severity band
    if "ghi_score" in d.columns:
        def band(v: float) -> str | None:
            if pd.isna(v):
                return None
            for lo, hi, name in GHI_BANDS:
                if lo <= v <= hi:
                    return name
            return None

        d["ghi_band"] = d["ghi_score"].map(band)

    return d


# --------------------------------------------------------------------------
# 4. Carry-forward with explicit age flag (no interpolation, ever)
# --------------------------------------------------------------------------
def carry_forward_surveys(df: pd.DataFrame) -> pd.DataFrame:
    d = df.sort_values(["iso3", "year"]).copy()

    for col in SURVEY_INDICATORS:
        if col not in d.columns:
            continue

        grp = d.groupby("iso3", sort=False)[col]
        # year of the most recent real observation, carried down
        obs_year = d["year"].where(d[col].notna())
        last_obs_year = obs_year.groupby(d["iso3"], sort=False).ffill()

        filled = grp.ffill()
        age = d["year"] - last_obs_year

        # refuse to publish a survey number older than MAX_CARRY_YEARS
        too_old = age > MAX_CARRY_YEARS
        filled = filled.mask(too_old)
        age = age.mask(too_old)

        d[col] = filled
        d[f"{col}_age_yrs"] = age

    return d


# --------------------------------------------------------------------------
# 5. Data quality report
# --------------------------------------------------------------------------
def dq_report(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    n_cells = len(df)
    for col in df.columns:
        if col in {"iso3", "year", "country_name", "region", "income_group", "capital", "ghi_band"}:
            continue
        s = pd.to_numeric(df[col], errors="coerce")
        non_null = int(s.notna().sum())
        rows.append(
            {
                "indicator": col,
                "non_null": non_null,
                "coverage_pct": round(non_null / n_cells * 100, 1),
                "countries": int(df.loc[s.notna(), "iso3"].nunique()),
                "year_min": df.loc[s.notna(), "year"].min(),
                "year_max": df.loc[s.notna(), "year"].max(),
                "mean": round(s.mean(), 3) if non_null else None,
                "min": round(s.min(), 3) if non_null else None,
                "max": round(s.max(), 3) if non_null else None,
            }
        )
    return pd.DataFrame(rows).sort_values("coverage_pct", ascending=False)


# --------------------------------------------------------------------------
def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)

    print("Loading sources ...")
    dim = build_country_dim()
    wb = load_worldbank()
    owid = load_owid()
    fao, fao_unmatched, censored_log = load_faostat()

    print("\nMerging on (iso3, year) ...")
    panel = wb.merge(owid, on=["iso3", "year"], how="outer", suffixes=("", "_owid"))
    panel = panel.merge(fao, on=["iso3", "year"], how="outer", suffixes=("", "_fao"))
    print(f"  merged shape: {panel.shape}")

    # --- DQ treatment: restrict to the analysable window ---
    before = len(panel)
    panel = panel[(panel["year"] >= YEAR_MIN) & (panel["year"] <= YEAR_MAX)]
    print(f"  restricted to {YEAR_MIN}-{YEAR_MAX}: dropped {before - len(panel):,} rows "
          f"(pre-1961 historical reconstructions + partial-year 2026)")

    # --- attach country dimension, split aggregates from countries ---
    panel = panel.merge(
        dim[["iso3", "country_name", "region", "income_group", "is_aggregate", "lat", "lon"]],
        on="iso3",
        how="left",
    )

    unknown = panel[panel["country_name"].isna()]["iso3"].dropna().unique()
    if len(unknown):
        print(f"  !! {len(unknown)} iso3 codes not in World Bank country list: {sorted(unknown)[:12]}")

    aggregates = panel[panel["is_aggregate"] == True]  # noqa: E712
    countries = panel[panel["is_aggregate"] != True]  # noqa: E712
    print(f"  split: {countries['iso3'].nunique()} countries / {aggregates['iso3'].nunique()} aggregates")

    print("\nDeriving metrics ...")
    countries = add_derived(countries)

    print("Carrying survey indicators forward (max %d yrs, with age flags) ..." % MAX_CARRY_YEARS)
    countries = carry_forward_surveys(countries)

    # tidy column order
    lead = ["iso3", "country_name", "region", "income_group", "year", "lat", "lon"]
    rest = [c for c in countries.columns if c not in lead + ["is_aggregate"]]
    countries = countries[lead + sorted(rest)].sort_values(["country_name", "year"])

    countries.to_csv(PROCESSED / "master_panel.csv", index=False)
    aggregates.to_csv(PROCESSED / "aggregates_panel.csv", index=False)
    dim.to_csv(PROCESSED / "country_dim.csv", index=False)
    fao_unmatched.to_csv(TABLES / "unmatched_areas.csv", index=False)
    censored_log.to_csv(TABLES / "censored_observations.csv", index=False)

    rep = dq_report(countries)
    rep.to_csv(TABLES / "dq_report.csv", index=False)

    print("\n" + "=" * 70)
    print("MASTER PANEL BUILT")
    print("=" * 70)
    print(f"  rows        : {len(countries):,}")
    print(f"  columns     : {countries.shape[1]}")
    print(f"  countries   : {countries['iso3'].nunique()}")
    print(f"  years       : {countries['year'].min()}-{countries['year'].max()}")
    print(f"  -> {PROCESSED / 'master_panel.csv'}")
    print(f"\n  aggregates kept separately: {len(aggregates):,} rows -> aggregates_panel.csv")
    print(f"  dq report                 : {TABLES / 'dq_report.csv'}")

    print("\nTop 20 indicators by coverage:")
    print(rep.head(20)[["indicator", "coverage_pct", "countries", "year_min", "year_max"]].to_string(index=False))
    print("\nSparsest 12 indicators:")
    print(rep.tail(12)[["indicator", "coverage_pct", "countries", "year_min", "year_max"]].to_string(index=False))


if __name__ == "__main__":
    main()
