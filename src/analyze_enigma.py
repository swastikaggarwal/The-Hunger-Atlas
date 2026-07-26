"""
Step 5c - The residual question: what is NOT explained by the drivers?
======================================================================
M5 threw up a counterintuitive result: adolescent fertility came out with a
NEGATIVE coefficient on child wasting. More teenage pregnancy, less wasting?
That is almost certainly a regional confound, not a causal effect - teenage
pregnancy is concentrated in Sub-Saharan Africa, which has HIGH stunting but
comparatively LOW wasting, while South Asia is the reverse.

That pattern has a name in the nutrition literature: the "Asian Enigma" -
South Asia has worse child wasting than Africa despite higher incomes.

This script tests it properly:
  1. fit the driver model with REGION controls
  2. measure the residual South Asia penalty
  3. rank every country by (actual - predicted) wasting
  4. locate India in that ranking

If India is worse than its own drivers predict, the story is not "India is
poor" - it is "something specific to India is unaccounted for".
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

from analyze_drivers import TABLES, build_cross_section

pd.set_option("display.width", 210)
pd.set_option("display.max_columns", 30)


def main() -> None:
    df = build_cross_section()

    predictors = ["log_gdp", "basic_sanitation_pct", "low_birthweight_pct", "rural_population_pct"]
    cols = ["iso3", "country_name", "region", "year", "wasting_u5_pct"] + predictors
    d = df[cols].dropna().copy()
    print(f"\nmodelling set: {len(d)} countries")
    print("\nregion counts:")
    print(d.region.value_counts().to_string())

    # ---------------------------------------------------------------
    # 1. baseline model, no region controls
    # ---------------------------------------------------------------
    X = sm.add_constant(d[predictors])
    base = sm.OLS(d["wasting_u5_pct"], X).fit()
    print(f"\nbaseline model      R2 = {base.rsquared:.3f}")

    # ---------------------------------------------------------------
    # 2. add region dummies (reference = Sub-Saharan Africa)
    # ---------------------------------------------------------------
    dummies = pd.get_dummies(d["region"], prefix="rg", drop_first=False).astype(float)
    ref = "rg_Sub-Saharan Africa"
    if ref in dummies.columns:
        dummies = dummies.drop(columns=[ref])

    Xr = sm.add_constant(pd.concat([d[predictors], dummies], axis=1))
    regmod = sm.OLS(d["wasting_u5_pct"], Xr).fit()

    print(f"region-controlled   R2 = {regmod.rsquared:.3f}"
          f"   (+{regmod.rsquared - base.rsquared:.3f} from region alone)")
    print("\n" + "=" * 88)
    print("REGION EFFECTS on child wasting, vs Sub-Saharan Africa baseline")
    print("(percentage points of wasting NOT explained by income/sanitation/birthweight)")
    print("=" * 88)

    out = pd.DataFrame(
        {"term": regmod.params.index, "coef_pp": regmod.params.values.round(2),
         "p_value": regmod.pvalues.values.round(4)}
    )
    reg_rows = out[out.term.str.startswith("rg_")].copy()
    reg_rows["term"] = reg_rows["term"].str.replace("rg_", "", regex=False)
    reg_rows["verdict"] = np.where(
        reg_rows.p_value < 0.05,
        np.where(reg_rows.coef_pp > 0, "SIGNIFICANTLY WORSE than Africa", "significantly better"),
        "no significant difference",
    )
    print(reg_rows.sort_values("coef_pp", ascending=False).to_string(index=False))

    print("\nnon-region terms:")
    print(out[~out.term.str.startswith("rg_")].to_string(index=False))

    # ---------------------------------------------------------------
    # 3. residuals - who is worse than their own drivers predict?
    # ---------------------------------------------------------------
    d["predicted_wasting"] = base.predict(X)
    d["residual"] = d["wasting_u5_pct"] - d["predicted_wasting"]

    print("\n" + "=" * 88)
    print("WORST 15 UNDER-PERFORMERS - actual wasting far above what drivers predict")
    print("=" * 88)
    worst = d.nlargest(15, "residual")[
        ["country_name", "region", "year", "wasting_u5_pct", "predicted_wasting", "residual"]
    ].round(2)
    print(worst.to_string(index=False))

    print("\n" + "=" * 88)
    print("BEST 10 OVER-PERFORMERS - doing better than their drivers predict")
    print("=" * 88)
    best = d.nsmallest(10, "residual")[
        ["country_name", "region", "year", "wasting_u5_pct", "predicted_wasting", "residual"]
    ].round(2)
    print(best.to_string(index=False))

    # ---------------------------------------------------------------
    # 4. India specifically
    # ---------------------------------------------------------------
    print("\n" + "=" * 88)
    print("INDIA")
    print("=" * 88)
    if "IND" in set(d.iso3):
        row = d[d.iso3 == "IND"].iloc[0]
        rank = int((d.residual > row.residual).sum()) + 1
        print(f"  survey year          : {int(row.year)}")
        print(f"  actual wasting       : {row.wasting_u5_pct:.1f}%")
        print(f"  predicted by drivers : {row.predicted_wasting:.1f}%")
        print(f"  UNEXPLAINED EXCESS   : {row.residual:+.1f} pp")
        print(f"  rank of unexplained excess: #{rank} of {len(d)} countries")
        print()
        print("  India's driver values vs the global median:")
        for p in predictors:
            med = d[p].median()
            print(f"    {p:<24} India={row[p]:>9.2f}   world median={med:>9.2f}")
    else:
        print("  India not in the complete-case modelling set")

    # South Asia summary
    sa = d[d.region == "South Asia"]
    if len(sa):
        print("\n  South Asia as a whole:")
        print(sa[["country_name", "wasting_u5_pct", "predicted_wasting", "residual"]]
              .round(2).sort_values("residual", ascending=False).to_string(index=False))
        print(f"\n  mean unexplained excess in South Asia: {sa.residual.mean():+.2f} pp")
        print(f"  mean unexplained excess elsewhere    : {d[d.region != 'South Asia'].residual.mean():+.2f} pp")

    d.round(3).to_csv(TABLES / "wasting_residuals.csv", index=False)
    reg_rows.to_csv(TABLES / "region_effects.csv", index=False)
    print(f"\nsaved -> {TABLES / 'wasting_residuals.csv'}")


if __name__ == "__main__":
    main()
