"""
Step 5a - What actually causes child hunger? Multivariate analysis.
===================================================================
Step 4's bivariate correlations are hypotheses, not findings. Sanitation
correlating -0.65 with wasting may just mean "rich countries have toilets".
This script controls for income and asks which drivers survive.

Also compares STUNTING vs WASTING, which are different diseases:
  stunting = chronic, cumulative undernutrition (height-for-age)
  wasting  = acute, recent weight loss        (weight-for-height)
If they have different drivers, they need different policies.

Outputs: outputs/tables/regression_*.csv, vif.csv, cluster_profiles.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from statsmodels.stats.outliers_influence import variance_inflation_factor

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "outputs" / "tables"

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 40)


def build_cross_section() -> pd.DataFrame:
    """One row per country: its most recent REAL survey year.

    Using carried-forward rows here would repeat the same survey value across
    years and fake precision, so we keep only rows where age_yrs == 0.
    """
    df = pd.read_csv(PROCESSED / "master_panel.csv")
    df = df[df["region"].notna()]  # drop territories with no WB metadata

    real = df[(df["wasting_u5_pct_age_yrs"] == 0) & df["wasting_u5_pct"].notna()]
    latest = real.sort_values("year").groupby("iso3").tail(1).copy()

    latest["log_gdp"] = np.log(latest["gdp_per_capita_ppp"])
    print(f"cross-section: {len(latest)} countries, survey years "
          f"{int(latest.year.min())}-{int(latest.year.max())}")
    return latest


def coverage(df: pd.DataFrame, cols: list[str]) -> None:
    print("\npredictor coverage on this cross-section:")
    for c in cols:
        n = int(df[c].notna().sum()) if c in df.columns else 0
        print(f"  {c:<32} {n:>4} / {len(df)}")


def run_ols(df: pd.DataFrame, target: str, predictors: list[str], label: str) -> pd.DataFrame | None:
    cols = [target] + predictors
    d = df[cols].dropna()
    if len(d) < len(predictors) + 15:
        print(f"\n### {label}: only {len(d)} complete cases - too few, skipped")
        return None

    y = d[target]
    X = d[predictors]

    # standardise so coefficients are directly comparable in effect size
    Xz = (X - X.mean()) / X.std()
    Xz = sm.add_constant(Xz)

    model = sm.OLS(y, Xz).fit()

    print(f"\n{'=' * 82}")
    print(f"{label}   n={len(d)}   R2={model.rsquared:.3f}   adj-R2={model.rsquared_adj:.3f}")
    print("=" * 82)
    out = pd.DataFrame(
        {
            "predictor": model.params.index,
            "std_coef": model.params.values.round(3),
            "std_err": model.bse.values.round(3),
            "t": model.tvalues.values.round(2),
            "p_value": model.pvalues.values.round(4),
        }
    )
    out["significant"] = np.where(
        out.p_value < 0.01, "*** p<.01",
        np.where(out.p_value < 0.05, "**  p<.05",
                 np.where(out.p_value < 0.10, "*   p<.10", "    ns")),
    )
    out = out[out.predictor != "const"].sort_values("std_coef", key=abs, ascending=False)
    print(out.to_string(index=False))
    print(f"\n  interpretation: std_coef = change in {target} (pp) per 1 SD of the driver,")
    print("  holding the others constant. Bigger |value| = bigger real effect.")

    out.insert(0, "model", label)
    out.insert(1, "target", target)
    out.insert(2, "n", len(d))
    out.insert(3, "r_squared", round(model.rsquared, 3))
    return out


def check_vif(df: pd.DataFrame, predictors: list[str]) -> pd.DataFrame:
    d = df[predictors].dropna()
    X = sm.add_constant((d - d.mean()) / d.std())
    rows = [
        {"predictor": X.columns[i], "VIF": round(variance_inflation_factor(X.values, i), 2)}
        for i in range(1, X.shape[1])
    ]
    vif = pd.DataFrame(rows).sort_values("VIF", ascending=False)
    print(f"\n{'=' * 60}\nMULTICOLLINEARITY (VIF > 5 = predictors overlap too much)\n{'=' * 60}")
    print(vif.to_string(index=False))
    return vif


def cluster_hunger_types(df: pd.DataFrame, k: int = 4) -> pd.DataFrame:
    """Are there distinct TYPES of hunger, or is it one spectrum?"""
    feats = [
        "wasting_u5_pct", "stunting_u5_pct", "undernourishment_pct",
        "obesity_adult_pct", "conflict_deaths_per_100k", "log_gdp",
        "basic_sanitation_pct", "anemia_children_pct",
    ]
    d = df[["iso3", "country_name", "region"] + feats].dropna()
    print(f"\n{'=' * 82}\nCLUSTERING - {len(d)} countries on {len(feats)} features, k={k}\n{'=' * 82}")

    X = StandardScaler().fit_transform(d[feats])
    km = KMeans(n_clusters=k, random_state=42, n_init=20)
    d["cluster"] = km.fit_predict(X)

    profile = d.groupby("cluster")[feats].mean().round(2)
    profile["n_countries"] = d.groupby("cluster").size()
    print("\nCluster profiles (means):")
    print(profile.to_string())

    print("\nMembers:")
    for c in sorted(d.cluster.unique()):
        members = d[d.cluster == c].sort_values("wasting_u5_pct", ascending=False)
        names = ", ".join(members.country_name.head(14))
        print(f"\n  Cluster {c} (n={len(members)}): {names}"
              + (" ..." if len(members) > 14 else ""))
        if "IND" in set(members.iso3):
            print("     >>> INDIA IS IN THIS CLUSTER <<<")

    d.to_csv(TABLES / "cluster_assignments.csv", index=False)
    profile.to_csv(TABLES / "cluster_profiles.csv")
    return d


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    df = build_cross_section()

    candidates = [
        "log_gdp", "basic_sanitation_pct", "female_literacy_pct", "low_birthweight_pct",
        "rural_population_pct", "poverty_215_pct", "caloric_consumption_cv",
        "cereal_share_of_energy_pct", "animal_protein_share_pct", "conflict_deaths_per_100k",
        "food_production_index", "anemia_women_nonpreg_pct", "fertility_rate",
        "exclusive_breastfeeding_pct", "calorie_surplus_kcal",
        # maternal block added in Step 5b
        "anemia_pregnant_pct", "adolescent_fertility_per_1000", "maternal_mortality_per_100k",
        "antenatal_care_pct", "women_married_by_18_pct", "female_secondary_enrollment_pct",
    ]
    coverage(df, candidates)

    results = []

    # --- Model 1: the core specification, good coverage ---
    core = ["log_gdp", "basic_sanitation_pct", "low_birthweight_pct", "rural_population_pct"]
    results.append(run_ols(df, "wasting_u5_pct", core, "M1 wasting ~ core"))
    results.append(run_ols(df, "stunting_u5_pct", core, "M1 stunting ~ core (same predictors)"))

    # --- Model 2: add maternal / gender factors ---
    maternal = core + ["anemia_women_nonpreg_pct", "fertility_rate"]
    results.append(run_ols(df, "wasting_u5_pct", maternal, "M2 wasting ~ core + maternal"))
    results.append(run_ols(df, "stunting_u5_pct", maternal, "M2 stunting ~ core + maternal"))

    # --- Model 3: does FOOD PRODUCTION add anything at all? ---
    food = core + ["food_production_index"]
    results.append(run_ols(df, "wasting_u5_pct", food, "M3 wasting ~ core + FOOD PRODUCTION"))

    # --- Model 4: female literacy (lower coverage, run separately) ---
    educ = ["log_gdp", "basic_sanitation_pct", "female_literacy_pct", "low_birthweight_pct"]
    results.append(run_ols(df, "wasting_u5_pct", educ, "M4 wasting ~ core + female literacy"))
    results.append(run_ols(df, "stunting_u5_pct", educ, "M4 stunting ~ core + female literacy"))

    # --- Model 5: THE MATERNAL HYPOTHESIS, tested directly ---
    mat_deep = [
        "log_gdp", "low_birthweight_pct", "anemia_pregnant_pct",
        "adolescent_fertility_per_1000", "female_secondary_enrollment_pct",
    ]
    results.append(run_ols(df, "wasting_u5_pct", mat_deep, "M5 wasting ~ MATERNAL PATHWAY"))
    results.append(run_ols(df, "stunting_u5_pct", mat_deep, "M5 stunting ~ MATERNAL PATHWAY"))

    # --- Model 6: is low birthweight itself explained by maternal factors?
    #     If yes, we have a causal CHAIN, not just a correlation. ---
    lbw_drivers = [
        "log_gdp", "anemia_pregnant_pct", "adolescent_fertility_per_1000",
        "female_secondary_enrollment_pct", "basic_sanitation_pct",
    ]
    results.append(run_ols(df, "low_birthweight_pct", lbw_drivers, "M6 LOW BIRTHWEIGHT ~ maternal"))

    vif = check_vif(df, core)
    vif.to_csv(TABLES / "vif.csv", index=False)

    allres = pd.concat([r for r in results if r is not None], ignore_index=True)
    allres.to_csv(TABLES / "regression_results.csv", index=False)
    print(f"\nsaved -> {TABLES / 'regression_results.csv'}")

    cluster_hunger_types(df, k=4)


if __name__ == "__main__":
    main()
