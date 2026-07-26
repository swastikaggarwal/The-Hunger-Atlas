"""
Step 4 - Load the star schema into Microsoft SQL Server
=======================================================
Target : localhost\\SQLEXPRESS  (SQL Server 2022, Windows auth)
Creates: database [HungerAnalytics], runs sql/01_schema.sql, loads all tables.

Run:  python build_sql.py
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pyodbc
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
INTERIM = ROOT / "data" / "interim"
SQLDIR = ROOT / "sql"

SERVER = r"localhost\SQLEXPRESS"
DATABASE = "HungerAnalytics"
DRIVER = "ODBC Driver 17 for SQL Server"

MASTER_CONN = (
    f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE=master;"
    "Trusted_Connection=yes;TrustServerCertificate=yes;"
)
ENGINE_URL = (
    f"mssql+pyodbc://@{SERVER}/{DATABASE}"
    f"?driver={DRIVER.replace(' ', '+')}&trusted_connection=yes&TrustServerCertificate=yes"
)

# ---------------------------------------------------------------------------
# Indicator metadata: category / unit / source / whether high values are bad.
# Drives Power BI grouping and conditional formatting.
# ---------------------------------------------------------------------------
META: dict[str, tuple[str, str, str, bool, bool]] = {
    # code: (category, unit, source, is_survey_based, higher_is_worse)
    "undernourishment_pct":          ("Hunger Outcome", "% of population", "World Bank/FAO", False, True),
    "pou_fao_pct":                   ("Hunger Outcome", "% of population", "FAO", False, True),
    "food_insecure_mod_sev_pct":     ("Hunger Outcome", "% of population", "World Bank/FAO", False, True),
    "food_insecure_severe_pct":      ("Hunger Outcome", "% of population", "World Bank/FAO", False, True),
    "fies_severe_pct":               ("Hunger Outcome", "% of population", "FAO FIES", False, True),
    "undernourished_people":         ("Hunger Outcome", "people", "FAO", False, True),
    "undernourished_millions_fao":   ("Hunger Outcome", "millions", "FAO", False, True),
    "ghi_score":                     ("Index", "score 0-100", "GHI", False, True),
    "stunting_u5_pct":               ("Child Nutrition", "% of under-5s", "UNICEF/WHO/WB", True, True),
    "wasting_u5_pct":                ("Child Nutrition", "% of under-5s", "UNICEF/WHO/WB", True, True),
    "underweight_u5_pct":            ("Child Nutrition", "% of under-5s", "UNICEF/WHO/WB", True, True),
    "overweight_u5_pct":             ("Child Nutrition", "% of under-5s", "FAO", False, True),
    "under5_mortality_per_1000":     ("Child Nutrition", "per 1,000 births", "UN IGME", False, True),
    "low_birthweight_pct":           ("Child Nutrition", "% of newborns", "FAO/UNICEF", True, True),
    "exclusive_breastfeeding_pct":   ("Child Nutrition", "% of infants 0-5m", "FAO/UNICEF", True, False),
    "stunted_children_millions":     ("Child Nutrition", "millions", "FAO", False, True),
    "wasted_children_millions":      ("Child Nutrition", "millions", "FAO", False, True),
    "anemia_children_pct":           ("Micronutrient", "% of children 6-59m", "WHO", True, True),
    "anemia_women_nonpreg_pct":      ("Micronutrient", "% of women", "WHO", True, True),
    "anemic_women_millions":         ("Micronutrient", "millions", "FAO", False, True),
    "kcal_per_capita_day":           ("Food Supply", "kcal/capita/day", "FAO FBS", False, False),
    "des_kcal":                      ("Food Supply", "kcal/capita/day", "FAO", False, False),
    "avg_energy_req_kcal":           ("Food Supply", "kcal/capita/day", "FAO", False, False),
    "min_energy_req_kcal":           ("Food Supply", "kcal/capita/day", "FAO", False, False),
    "des_adequacy_pct":              ("Food Supply", "% of requirement", "FAO", False, False),
    "calorie_surplus_kcal":          ("Food Supply", "kcal/capita/day", "Derived", False, False),
    "protein_g_per_capita_day":      ("Diet Quality", "g/capita/day", "FAO FBS", False, False),
    "animal_protein_g":              ("Diet Quality", "g/capita/day", "FAO", False, False),
    "animal_protein_share_pct":      ("Diet Quality", "%", "Derived", False, False),
    "cereal_share_of_energy_pct":    ("Diet Quality", "% of energy", "FAO", False, True),
    "fat_g_per_capita_day":          ("Diet Quality", "g/capita/day", "FAO FBS", False, False),
    "cost_healthy_diet_ppp_per_day": ("Diet Quality", "PPP $/day", "FAO/WB", False, True),
    "caloric_consumption_cv":        ("Distribution", "coefficient", "FAO", False, True),
    "caloric_loss_retail_pct":       ("Distribution", "%", "FAO", False, True),
    "food_supply_variability":       ("Distribution", "kcal/capita/day", "FAO", False, True),
    "cereal_import_dependency_pct":  ("Distribution", "%", "FAO", False, True),
    "food_import_burden_pct":        ("Distribution", "%", "FAO", False, True),
    "gdp_per_capita_ppp":            ("Economic", "PPP $ (2021)", "World Bank", False, False),
    "poverty_215_pct":               ("Economic", "% below $2.15/day", "World Bank", True, True),
    "gini_index":                    ("Economic", "0-100", "World Bank", True, True),
    "inflation_cpi_pct":             ("Economic", "% annual", "World Bank", False, True),
    "unemployment_pct":              ("Economic", "% of labour force", "World Bank", False, True),
    "food_production_index":         ("Agriculture", "index 2014-16=100", "FAO", False, False),
    "agri_land_pct":                 ("Agriculture", "% of land", "World Bank", False, False),
    "agri_value_added_pct_gdp":      ("Agriculture", "% of GDP", "World Bank", False, False),
    "irrigation_pct":                ("Agriculture", "% arable land", "FAO", False, False),
    "basic_water_pct":               ("WASH & Education", "% of population", "WHO/UNICEF", False, False),
    "basic_sanitation_pct":          ("WASH & Education", "% of population", "WHO/UNICEF", False, False),
    "female_literacy_pct":           ("WASH & Education", "% of women 15+", "UNESCO", True, False),
    "female_lower_sec_educ_pct":     ("WASH & Education", "% of women", "UNESCO", True, False),
    "health_expenditure_pct_gdp":    ("WASH & Education", "% of GDP", "WHO", False, False),
    "births_attended_skilled_pct":   ("WASH & Education", "% of births", "WHO", True, False),
    "rail_density":                  ("WASH & Education", "km/100 sq km", "FAO", False, False),
    "population_total":              ("Demography", "people", "UN/World Bank", False, False),
    "population_0_14":               ("Demography", "people", "UN/World Bank", False, False),
    "rural_population_pct":          ("Demography", "% of population", "World Bank", False, False),
    "fertility_rate":                ("Demography", "births per woman", "World Bank", False, False),
    "conflict_deaths":               ("Shocks", "deaths", "UCDP", False, True),
    "conflict_deaths_per_100k":      ("Shocks", "per 100k", "Derived", False, True),
    "disaster_deaths_all":           ("Shocks", "deaths", "EM-DAT", False, True),
    "disaster_deaths_drought":       ("Shocks", "deaths", "EM-DAT", False, True),
    "disaster_deaths_flood":         ("Shocks", "deaths", "EM-DAT", False, True),
    "disaster_deaths_storm":         ("Shocks", "deaths", "EM-DAT", False, True),
    "disaster_deaths_extreme_temp":  ("Shocks", "deaths", "EM-DAT", False, True),
    "disaster_deaths_per_100k":      ("Shocks", "per 100k", "Derived", False, True),
    "fi_female_pct":                 ("Gender", "% of adult women", "FAO", False, True),
    "fi_male_pct":                   ("Gender", "% of adult men", "FAO", False, True),
    "fi_gender_gap_pp":              ("Gender", "percentage points", "Derived", False, True),
    "obesity_adult_pct":             ("Double Burden", "% of adults", "FAO/WHO", False, True),
    "double_burden_score":           ("Double Burden", "sum of %", "Derived", False, True),
    "undernourished_people_calc":    ("Derived", "people", "Derived", False, True),
    "food_insecure_people_calc":     ("Derived", "people", "Derived", False, True),
    "calorie_margin_over_min_kcal":  ("Derived", "kcal/capita/day", "Derived", False, False),
    "healthy_diet_vs_poverty_line":  ("Derived", "ratio", "Derived", False, True),
    "total_protein_g_fao":           ("Diet Quality", "g/capita/day", "FAO", False, False),
}

NON_INDICATOR = {
    "iso3", "country_name", "region", "income_group", "year", "lat", "lon",
    "is_aggregate", "ghi_band",
}


def prettify(code: str) -> str:
    return code.replace("_", " ").replace("pct", "%").replace("u5", "under-5").strip().capitalize()


# ---------------------------------------------------------------------------
def create_database() -> None:
    cn = pyodbc.connect(MASTER_CONN, autocommit=True)
    cur = cn.cursor()
    cur.execute(
        f"IF DB_ID('{DATABASE}') IS NULL BEGIN "
        f"  CREATE DATABASE [{DATABASE}]; "
        f"END"
    )
    print(f"  database [{DATABASE}] ready")
    cn.close()


def run_schema() -> None:
    ddl = (SQLDIR / "01_schema.sql").read_text(encoding="utf-8")
    batches = [b.strip() for b in re.split(r"^\s*GO\s*$", ddl, flags=re.MULTILINE) if b.strip()]

    conn_str = MASTER_CONN.replace("DATABASE=master", f"DATABASE={DATABASE}")
    cn = pyodbc.connect(conn_str, autocommit=True)
    cur = cn.cursor()
    for i, batch in enumerate(batches, 1):
        try:
            cur.execute(batch)
        except Exception as exc:  # noqa: BLE001
            raise SystemExit(f"schema batch {i} failed:\n{batch[:300]}\n\n{exc}") from exc
    cn.close()
    print(f"  schema applied ({len(batches)} batches)")


def get_engine():
    return create_engine(ENGINE_URL, fast_executemany=True)


def load_table(engine, df: pd.DataFrame, name: str) -> None:
    df.to_sql(name, engine, if_exists="append", index=False, chunksize=2000)
    print(f"  loaded {name:<20} {len(df):>8,} rows")


# ---------------------------------------------------------------------------
def main() -> None:
    print("Connecting to SQL Server ...")
    create_database()
    run_schema()
    engine = get_engine()

    panel = pd.read_csv(PROCESSED / "master_panel.csv")

    # ---------------- dim_country ----------------
    print("\nLoading dimensions ...")
    dim_country = (
        panel[["iso3", "country_name", "region", "income_group", "lat", "lon"]]
        .dropna(subset=["iso3"])
        .drop_duplicates(subset=["iso3"])
        .rename(columns={"lat": "latitude", "lon": "longitude"})
    )
    dim_country["country_name"] = dim_country["country_name"].fillna(dim_country["iso3"])
    load_table(engine, dim_country, "dim_country")

    # ---------------- dim_year ----------------
    years = sorted(panel["year"].dropna().astype(int).unique())
    dim_year = pd.DataFrame(
        {
            "year_key": years,
            "decade": [f"{y // 10 * 10}s" for y in years],
            "is_sdg_era": [1 if y >= 2015 else 0 for y in years],
        }
    )
    load_table(engine, dim_year, "dim_year")

    # ---------------- dim_indicator ----------------
    age_cols = {c for c in panel.columns if c.endswith("_age_yrs")}
    ind_cols = [
        c for c in panel.columns
        if c not in NON_INDICATOR and c not in age_cols
        and pd.api.types.is_numeric_dtype(panel[c])
    ]
    rows = []
    for c in ind_cols:
        cat, unit, src, survey, worse = META.get(c, ("Other", None, "Multiple", False, None))
        rows.append(
            {
                "indicator_code": c,
                "indicator_name": prettify(c),
                "category": cat,
                "unit": unit,
                "source": src,
                "is_survey_based": int(survey),
                "higher_is_worse": None if worse is None else int(worse),
            }
        )
    dim_indicator = pd.DataFrame(rows)
    load_table(engine, dim_indicator, "dim_indicator")

    # ---------------- fact_hunger ----------------
    print("\nBuilding fact_hunger (wide -> long) ...")
    key_country = pd.read_sql("SELECT country_key, iso3 FROM dim_country", engine)
    key_ind = pd.read_sql("SELECT indicator_key, indicator_code FROM dim_indicator", engine)

    long = panel.melt(
        id_vars=["iso3", "year"], value_vars=ind_cols,
        var_name="indicator_code", value_name="value",
    ).dropna(subset=["value"])

    # attach the matching data_age_yrs where the indicator has one
    age_long = panel.melt(
        id_vars=["iso3", "year"], value_vars=sorted(age_cols),
        var_name="indicator_code", value_name="data_age_yrs",
    ).dropna(subset=["data_age_yrs"])
    age_long["indicator_code"] = age_long["indicator_code"].str.replace("_age_yrs", "", regex=False)

    long = long.merge(age_long, on=["iso3", "year", "indicator_code"], how="left")
    long = long.merge(key_country, on="iso3").merge(key_ind, on="indicator_code")
    long["year_key"] = long["year"].astype(int)

    fact = long[["country_key", "year_key", "indicator_key", "value", "data_age_yrs"]]
    fact = fact[pd.to_numeric(fact["value"], errors="coerce").notna()]
    fact = fact.replace([float("inf"), float("-inf")], pd.NA).dropna(subset=["value"])
    load_table(engine, fact, "fact_hunger")

    # ---------------- food prices ----------------
    print("\nBuilding food price facts ...")
    prices = pd.read_csv(INTERIM / "wfp_food_prices.csv", low_memory=False)
    prices["price_date"] = pd.to_datetime(prices["date"], errors="coerce")
    prices = prices.dropna(subset=["price_date"])

    # DQ fix #3: Bangladesh had a 1900-08-15 row - impossible, drop pre-1990
    before = len(prices)
    prices = prices[prices["price_date"] >= "1990-01-01"]
    if before - len(prices):
        print(f"  dropped {before - len(prices)} implausible pre-1990 price rows")

    dim_commodity = (
        prices[["commodity_id", "commodity", "category"]]
        .dropna(subset=["commodity_id"])
        .drop_duplicates(subset=["commodity_id"])
    )
    dim_commodity["commodity_id"] = dim_commodity["commodity_id"].astype(str)
    load_table(engine, dim_commodity, "dim_commodity")

    dim_market = (
        prices[["market_id", "market", "admin1", "admin2", "iso3", "latitude", "longitude"]]
        .dropna(subset=["market_id"])
        .drop_duplicates(subset=["market_id", "iso3"])
    )
    dim_market["market_id"] = dim_market["market_id"].astype(str)
    for c in ("latitude", "longitude"):
        dim_market[c] = pd.to_numeric(dim_market[c], errors="coerce")
    load_table(engine, dim_market, "dim_market")

    key_market = pd.read_sql("SELECT market_key, market_id, iso3 FROM dim_market", engine)
    key_comm = pd.read_sql("SELECT commodity_key, commodity_id FROM dim_commodity", engine)

    prices["market_id"] = prices["market_id"].astype(str)
    prices["commodity_id"] = prices["commodity_id"].astype(str)

    fp = (
        prices.merge(key_country, on="iso3")
        .merge(key_market, on=["market_id", "iso3"], how="left")
        .merge(key_comm, on="commodity_id")
    )
    fp["year_key"] = fp["price_date"].dt.year
    fp["month_num"] = fp["price_date"].dt.month
    for c in ("price", "usdprice"):
        fp[c] = pd.to_numeric(fp[c], errors="coerce")

    fact_prices = fp[
        ["country_key", "market_key", "commodity_key", "price_date", "year_key",
         "month_num", "price", "usdprice", "currency", "unit", "pricetype"]
    ].rename(columns={"usdprice": "usd_price", "pricetype": "price_type"})
    fact_prices["price_date"] = fact_prices["price_date"].dt.date

    load_table(engine, fact_prices, "fact_food_prices")

    # ---------------- verify ----------------
    print("\n" + "=" * 62)
    print("DATABASE LOADED")
    print("=" * 62)
    with engine.connect() as cn:
        for t in ["dim_country", "dim_year", "dim_indicator", "dim_commodity",
                  "dim_market", "fact_hunger", "fact_food_prices"]:
            n = cn.execute(text(f"SELECT COUNT(*) FROM dbo.{t}")).scalar()
            print(f"  {t:<20} {n:>10,} rows")

    print(f"\n  Server  : {SERVER}")
    print(f"  Database: {DATABASE}")
    print("  Auth    : Windows (Trusted_Connection)")


if __name__ == "__main__":
    main()
