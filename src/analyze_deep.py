"""
Step 5e - Deep-dive analyses
=============================
Q1  What do over-performers share that under-performers don't?
Q2  India's own trajectory: stunting vs wasting over two decades
Q4  Double burden - is obesity rising while wasting persists?
Q5  Absolute burden - rate ranking vs headcount ranking
Q6  The intergenerational loop
Q9  Anaemia: the indicator the Global Hunger Index leaves out
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm

from analyze_drivers import PROCESSED, TABLES, build_cross_section

pd.set_option("display.width", 210)
pd.set_option("display.max_columns", 40)

SEP = "=" * 88


def q1_overperformers() -> None:
    print(SEP)
    print("Q1  WHAT DO OVER-PERFORMERS SHARE?  (residual = actual - predicted wasting)")
    print(SEP)

    res = pd.read_csv(TABLES / "wasting_residuals.csv")
    panel = pd.read_csv(PROCESSED / "master_panel.csv")

    extra = [
        "anemia_women_nonpreg_pct", "anemia_pregnant_pct", "exclusive_breastfeeding_pct",
        "births_attended_skilled_pct", "antenatal_care_pct", "female_secondary_enrollment_pct",
        "adolescent_fertility_per_1000", "maternal_mortality_per_100k", "fertility_rate",
        "animal_protein_share_pct", "cereal_share_of_energy_pct", "caloric_consumption_cv",
        "female_literacy_pct", "women_married_by_18_pct", "poverty_215_pct",
    ]
    keep = ["iso3", "year"] + [c for c in extra if c in panel.columns]
    res = res.merge(panel[keep], on=["iso3", "year"], how="left")

    res["group"] = pd.cut(
        res["residual"],
        bins=[-np.inf, res.residual.quantile(0.25), res.residual.quantile(0.75), np.inf],
        labels=["OVER-performers", "middle", "UNDER-performers"],
    )

    rows = []
    for c in extra:
        if c not in res.columns:
            continue
        over = res.loc[res.group == "OVER-performers", c].dropna()
        under = res.loc[res.group == "UNDER-performers", c].dropna()
        if len(over) < 8 or len(under) < 8:
            continue
        # Welch t-test: unequal variances, unequal n
        t, p = sm.stats.ttest_ind(over, under, usevar="unequal")[:2]
        rows.append(
            {
                "characteristic": c,
                "over_performers": round(over.mean(), 2),
                "under_performers": round(under.mean(), 2),
                "difference": round(over.mean() - under.mean(), 2),
                "p_value": round(p, 4),
                "verdict": "SIGNIFICANT" if p < 0.05 else "ns",
            }
        )

    tab = pd.DataFrame(rows).sort_values("p_value")
    print(tab.to_string(index=False))
    tab.to_csv(TABLES / "overperformer_characteristics.csv", index=False)

    print("\n  Best over-performers:")
    print(res.nsmallest(8, "residual")[["country_name", "wasting_u5_pct", "predicted_wasting", "residual"]]
          .round(2).to_string(index=False))


def q2_india_trajectory() -> None:
    print("\n" + SEP)
    print("Q2  INDIA'S TRAJECTORY - did two decades of growth fix child nutrition?")
    print(SEP)

    panel = pd.read_csv(PROCESSED / "master_panel.csv")
    ind = panel[panel.iso3 == "IND"]

    # real survey observations only - carried-forward rows would fake a trend
    real = ind[ind["wasting_u5_pct_age_yrs"] == 0][
        ["year", "wasting_u5_pct", "stunting_u5_pct", "underweight_u5_pct",
         "anemia_children_pct", "gdp_per_capita_ppp", "poverty_215_pct"]
    ].dropna(subset=["wasting_u5_pct"])

    print("India - actual survey years only (no carried-forward values):\n")
    print(real.round(1).to_string(index=False))

    if len(real) >= 2:
        first, last = real.iloc[0], real.iloc[-1]
        span = int(last.year - first.year)
        print(f"\n  Change over {span} years ({int(first.year)} -> {int(last.year)}):")
        for c, label in [("stunting_u5_pct", "stunting"), ("wasting_u5_pct", "wasting"),
                         ("underweight_u5_pct", "underweight"), ("gdp_per_capita_ppp", "GDP/capita")]:
            if pd.notna(first.get(c)) and pd.notna(last.get(c)):
                delta = last[c] - first[c]
                pct = delta / first[c] * 100
                arrow = "IMPROVED" if (delta < 0 and c != "gdp_per_capita_ppp") else \
                        ("grew" if c == "gdp_per_capita_ppp" else "WORSENED / FLAT")
                print(f"    {label:<12} {first[c]:>9.1f} -> {last[c]:>9.1f}  "
                      f"({delta:+.1f}, {pct:+.0f}%)  {arrow}")

    real.to_csv(TABLES / "india_trajectory.csv", index=False)


def q4_double_burden() -> None:
    print("\n" + SEP)
    print("Q4  DOUBLE BURDEN - obesity rising while wasting persists?")
    print(SEP)

    panel = pd.read_csv(PROCESSED / "master_panel.csv")
    ind = panel[(panel.iso3 == "IND") & panel.obesity_adult_pct.notna()]
    print("India - adult obesity vs child wasting over time:")
    print(ind[["year", "obesity_adult_pct", "overweight_u5_pct", "wasting_u5_pct", "stunting_u5_pct"]]
          .dropna(subset=["obesity_adult_pct"]).round(1).tail(12).to_string(index=False))

    latest = (
        panel[panel.obesity_adult_pct.notna() & panel.wasting_u5_pct.notna() & panel.region.notna()]
        .sort_values("year").groupby("iso3").tail(1)
    )
    latest = latest.assign(double_burden=latest.obesity_adult_pct + latest.wasting_u5_pct)
    print("\n  Worst DOUBLE BURDEN (high obesity AND high wasting simultaneously):")
    print(latest.nlargest(12, "double_burden")[
        ["country_name", "year", "obesity_adult_pct", "wasting_u5_pct", "double_burden"]
    ].round(1).to_string(index=False))

    if "IND" in set(latest.iso3):
        r = latest[latest.iso3 == "IND"].iloc[0]
        rank = int((latest.double_burden > r.double_burden).sum()) + 1
        print(f"\n  India: obesity {r.obesity_adult_pct:.1f}% + wasting {r.wasting_u5_pct:.1f}% "
              f"= {r.double_burden:.1f}  (rank #{rank} of {len(latest)})")


def q5_absolute_burden() -> None:
    print("\n" + SEP)
    print("Q5  ABSOLUTE BURDEN - who has the most hungry PEOPLE, not the highest rate?")
    print(SEP)

    panel = pd.read_csv(PROCESSED / "master_panel.csv")
    latest = (
        panel[panel.wasted_children_millions.notna() & panel.region.notna()]
        .sort_values("year").groupby("iso3").tail(1)
    )
    print("Most WASTED CHILDREN in absolute terms (millions):")
    top = latest.nlargest(12, "wasted_children_millions")[
        ["country_name", "year", "wasted_children_millions", "wasting_u5_pct"]
    ]
    top["share_of_global_pct"] = (
        top.wasted_children_millions / latest.wasted_children_millions.sum() * 100
    )
    print(top.round(2).to_string(index=False))
    print(f"\n  global total in this set: {latest.wasted_children_millions.sum():.1f} million children")

    print("\n  Same comparison by RATE (the ranking most reports use):")
    print(latest.nlargest(8, "wasting_u5_pct")[
        ["country_name", "wasting_u5_pct", "wasted_children_millions"]
    ].round(2).to_string(index=False))

    for col, label in [("stunted_children_millions", "STUNTED children"),
                       ("anemic_women_millions", "ANAEMIC women"),
                       ("undernourished_millions_fao", "UNDERNOURISHED people")]:
        if col not in panel.columns:
            continue
        sub = panel[panel[col].notna() & panel.region.notna()].sort_values("year").groupby("iso3").tail(1)
        print(f"\n  Most {label} (millions):")
        print(sub.nlargest(6, col)[["country_name", "year", col]].round(2).to_string(index=False))

    top.to_csv(TABLES / "absolute_burden.csv", index=False)


def q6_intergenerational() -> None:
    print("\n" + SEP)
    print("Q6  THE INTERGENERATIONAL LOOP - does hunger transmit across generations?")
    print(SEP)

    df = build_cross_section()
    chain = [
        ("adolescent_fertility_per_1000", "anemia_pregnant_pct", "teen pregnancy -> maternal anaemia"),
        ("anemia_pregnant_pct", "low_birthweight_pct", "maternal anaemia -> low birthweight"),
        ("low_birthweight_pct", "wasting_u5_pct", "low birthweight -> child wasting"),
        ("low_birthweight_pct", "stunting_u5_pct", "low birthweight -> child stunting"),
        ("anemia_children_pct", "wasting_u5_pct", "child anaemia -> child wasting"),
        ("anemia_women_nonpreg_pct", "anemia_children_pct", "women anaemic -> children anaemic"),
        ("women_married_by_18_pct", "low_birthweight_pct", "child marriage -> low birthweight"),
    ]
    print("Link-by-link correlations along the hypothesised chain:\n")
    rows = []
    for a, b, label in chain:
        if a not in df.columns or b not in df.columns:
            continue
        d = df[[a, b]].dropna()
        if len(d) < 25:
            print(f"  {label:<44} n={len(d):>3}  too few, skipped")
            continue
        r = d[a].corr(d[b])
        stars = "***" if abs(r) > 0.5 else ("**" if abs(r) > 0.35 else ("*" if abs(r) > 0.2 else ""))
        print(f"  {label:<44} n={len(d):>3}  r={r:+.3f} {stars}")
        rows.append({"link": label, "n": len(d), "pearson_r": round(r, 3)})
    pd.DataFrame(rows).to_csv(TABLES / "intergenerational_chain.csv", index=False)

    print("\n  India's position on each stage of the life course (vs world median):")
    stages = [
        ("women_married_by_18_pct", "girls married before 18"),
        ("adolescent_fertility_per_1000", "adolescent births /1000"),
        ("anemia_women_nonpreg_pct", "women anaemic"),
        ("anemia_pregnant_pct", "pregnant women anaemic"),
        ("antenatal_care_pct", "antenatal care coverage"),
        ("low_birthweight_pct", "babies born underweight"),
        ("exclusive_breastfeeding_pct", "exclusively breastfed 0-5m"),
        ("wasting_u5_pct", "children wasted"),
        ("stunting_u5_pct", "children stunted"),
        ("anemia_children_pct", "children anaemic"),
    ]
    ind = df[df.iso3 == "IND"]
    if len(ind):
        ind = ind.iloc[0]
        print(f"\n  {'life stage':<32}{'India':>10}{'world med':>12}   flag")
        for c, label in stages:
            if c not in df.columns or pd.isna(ind.get(c)):
                continue
            med = df[c].median()
            worse = ind[c] > med if c not in ("antenatal_care_pct", "exclusive_breastfeeding_pct") else ind[c] < med
            print(f"  {label:<32}{ind[c]:>10.1f}{med:>12.1f}   {'<-- WORSE' if worse else 'better'}")


def q9_anaemia_missing_from_ghi() -> None:
    print("\n" + SEP)
    print("Q9  ANAEMIA - the strongest predictor the Global Hunger Index omits")
    print(SEP)
    print("  GHI components: undernourishment, child stunting, child wasting, child mortality.")
    print("  Anaemia is NOT one of them. Does it carry information they miss?\n")

    df = build_cross_section()
    preds = ["log_gdp", "basic_sanitation_pct", "low_birthweight_pct", "rural_population_pct"]

    for extra in [None, "anemia_children_pct", "anemia_women_nonpreg_pct"]:
        cols = preds + ([extra] if extra else [])
        d = df[["wasting_u5_pct"] + cols].dropna()
        if len(d) < 40:
            continue
        X = sm.add_constant((d[cols] - d[cols].mean()) / d[cols].std())
        m = sm.OLS(d["wasting_u5_pct"], X).fit()
        label = extra or "(baseline, no anaemia)"
        print(f"  {label:<28} n={len(d):>3}  R2={m.rsquared:.3f}  adjR2={m.rsquared_adj:.3f}", end="")
        if extra:
            print(f"   coef={m.params[extra]:+.3f}  p={m.pvalues[extra]:.4f}")
        else:
            print()

    print("\n  If adding anaemia raises R2 materially, GHI is discarding real signal.")


def main() -> None:
    q1_overperformers()
    q2_india_trajectory()
    q4_double_burden()
    q5_absolute_burden()
    q6_intergenerational()
    q9_anaemia_missing_from_ghi()


if __name__ == "__main__":
    main()
