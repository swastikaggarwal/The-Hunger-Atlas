"""
Step 6 - Publication figures
=============================
Palette validated with the dataviz validator (light surface #fcfcfb, all-pairs):
  CVD worst DE 9.2, normal-vision worst DE 24.0. Aqua sits below 3:1 contrast,
  so every chart using it ships visible direct labels (the relief rule).

One axis per chart, never two. Thin marks, recessive grid, legend whenever there
are 2+ series, selective direct labels rather than a number on every point.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sqlalchemy import create_engine

from build_sql import ENGINE_URL

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
FIGS = ROOT / "outputs" / "figures"
PROCESSED = ROOT / "data" / "processed"

# ---- design tokens (light surface) ----
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASE = "#c3c2b7"

BLUE = "#2a78d6"     # categorical slot 1 / sequential hue
ORANGE = "#eb6834"   # slot 2
AQUA = "#1baf7a"     # slot 3  (needs direct labels - contrast relief)
RED = "#e34948"      # diverging warm pole
CRITICAL = "#d03b3b"
GOODTXT = "#006300"

mpl.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"],
    "font.size": 10,
    "text.color": INK,
    "axes.labelcolor": INK2,
    "axes.edgecolor": BASE,
    "axes.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "legend.frameon": False,
    "figure.dpi": 130,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})


def style(ax, title: str, subtitle: str = "", xlabel: str = "", ylabel: str = "") -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(BASE)
    ax.spines["bottom"].set_color(BASE)
    # subtitle sits in the gap the title pad opens up; pad must exceed the
    # subtitle's own line height or the two overlap (caught by eyeballing the render)
    ax.set_title(title, fontsize=13, fontweight="bold", color=INK, loc="left",
                 pad=34 if subtitle else 10)
    if subtitle:
        ax.text(0, 1.018, subtitle, transform=ax.transAxes, fontsize=9.5,
                color=INK2, va="bottom")
    ax.set_xlabel(xlabel, fontsize=9.5)
    ax.set_ylabel(ylabel, fontsize=9.5)


def footnote(fig, text: str, color: str = INK2) -> None:
    """Caption below the axes. Inline captions kept colliding with the marks."""
    fig.subplots_adjust(bottom=0.24)
    fig.text(0.062, 0.012, text, fontsize=9, color=color, va="bottom", ha="left")


def save(fig, name: str) -> None:
    path = FIGS / f"{name}.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"  saved {path.name}")


# ---------------------------------------------------------------- fig 1
def fig_world_reversal() -> None:
    df = pd.read_csv(TABLES / "q1_world_undernourished_trend.csv")
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.plot(df.year, df.undernourished_millions, color=BLUE, lw=2, zorder=3)
    lo = df.loc[df.undernourished_millions.idxmin()]
    hi = df[df.year >= lo.year].loc[df[df.year >= lo.year].undernourished_millions.idxmax()]

    rev = df[df.year >= lo.year]
    ax.fill_between(rev.year, lo.undernourished_millions, rev.undernourished_millions,
                    color=RED, alpha=0.13, zorder=1)

    for pt, txt, dy in [(lo, f"{lo.undernourished_millions:.0f}M  ({int(lo.year)})\nlowest point", -46),
                        (hi, f"{hi.undernourished_millions:.0f}M  ({int(hi.year)})", 20)]:
        ax.scatter([pt.year], [pt.undernourished_millions], s=52, color=BLUE,
                   ec=SURFACE, lw=2, zorder=4)
        ax.annotate(txt, (pt.year, pt.undernourished_millions),
                    textcoords="offset points", xytext=(6, dy),
                    fontsize=9.5, color=INK, fontweight="600")

    ax.annotate(f"+{hi.undernourished_millions - lo.undernourished_millions:.0f} million\nsince 2017",
                xy=(2020.5, 660), fontsize=11, color=CRITICAL, fontweight="700", ha="center")

    ax.grid(axis="y", zorder=0)
    ax.set_ylim(500, 900)
    style(ax, "World hunger stopped falling in 2017 — and reversed",
          "People undernourished, millions · FAO via World Bank",
          ylabel="millions of people")
    save(fig, "01_world_reversal")


# ---------------------------------------------------------------- fig 2
def fig_different_drivers() -> None:
    df = pd.read_csv(TABLES / "regression_results.csv")
    m = df[df.model.str.startswith("M1")]
    wast = m[m.target == "wasting_u5_pct"].set_index("predictor")["std_coef"]
    stun = m[m.target == "stunting_u5_pct"].set_index("predictor")["std_coef"]

    labels = {
        "log_gdp": "GDP per capita",
        "basic_sanitation_pct": "Sanitation access",
        "low_birthweight_pct": "Low birthweight",
        "rural_population_pct": "Rural population",
    }
    order = list(labels)
    y = np.arange(len(order))
    h = 0.36

    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh(y + h / 2, [stun.get(k, 0) for k in order], height=h, color=BLUE, label="Stunting (chronic)")
    ax.barh(y - h / 2, [wast.get(k, 0) for k in order], height=h, color=ORANGE, label="Wasting (acute)")

    for i, k in enumerate(order):
        for val, off in [(stun.get(k, 0), h / 2), (wast.get(k, 0), -h / 2)]:
            ax.text(val + (0.16 if val >= 0 else -0.16), i + off, f"{val:+.2f}",
                    va="center", ha="left" if val >= 0 else "right",
                    fontsize=8.5, color=INK2)

    ax.axvline(0, color=BASE, lw=1)
    ax.set_yticks(y, [labels[k] for k in order])
    ax.grid(axis="x", zorder=0)
    ax.set_xlim(-5.6, 4.4)
    ax.legend(loc="lower right", fontsize=9.5)
    style(ax, "Stunting and wasting are different diseases",
          "Standardised regression coefficients · n=125 countries · negative = protective",
          xlabel="effect on prevalence (pp per 1 SD of driver)")
    footnote(fig, "Income and sanitation drive stunting. Neither is significant for wasting.",
             color=CRITICAL)
    save(fig, "02_different_drivers")


# ---------------------------------------------------------------- fig 3
def fig_india_outlier() -> None:
    df = pd.read_csv(TABLES / "wasting_residuals.csv")
    fig, ax = plt.subplots(figsize=(8.2, 6.4))

    other = df[df.iso3 != "IND"]
    ax.scatter(other.predicted_wasting, other.wasting_u5_pct, s=34, color=BLUE,
               alpha=0.5, ec=SURFACE, lw=0.7, zorder=3, label="Countries (n=125)")

    lim = [0, max(df.wasting_u5_pct.max(), df.predicted_wasting.max()) + 2]
    ax.plot(lim, lim, color=MUTED, lw=1.2, ls="--", zorder=2)
    ax.text(lim[1] - 0.4, lim[1] - 1.6, "as predicted", color=MUTED, fontsize=9,
            ha="right", rotation=38)

    ind = df[df.iso3 == "IND"].iloc[0]
    ax.scatter([ind.predicted_wasting], [ind.wasting_u5_pct], s=190, color=CRITICAL,
               ec=SURFACE, lw=2.2, zorder=5, label="India")
    # place the callout to the RIGHT of the point - to its left it collided
    # with the legend block in the upper-left corner
    ax.annotate(
        f"INDIA\npredicted {ind.predicted_wasting:.1f}%\nactual {ind.wasting_u5_pct:.1f}%\n"
        f"+{ind.residual:.1f} pp unexplained",
        (ind.predicted_wasting, ind.wasting_u5_pct), textcoords="offset points",
        xytext=(20, -26), fontsize=10, color=CRITICAL, fontweight="bold",
    )
    ax.plot([ind.predicted_wasting, ind.predicted_wasting],
            [ind.predicted_wasting, ind.wasting_u5_pct],
            color=CRITICAL, lw=1.6, ls=":", zorder=4)

    for _, r in df.nsmallest(4, "residual").iterrows():
        ax.annotate(r.country_name, (r.predicted_wasting, r.wasting_u5_pct),
                    textcoords="offset points", xytext=(7, -3), fontsize=8.5, color=GOODTXT)

    ax.grid(zorder=0)
    ax.set_xlim(0, lim[1]); ax.set_ylim(0, lim[1])
    ax.legend(loc="upper left", fontsize=9.5)
    style(ax, "India is the world's largest unexplained case of child wasting",
          "Actual vs predicted by income, sanitation, birthweight and rural share",
          xlabel="predicted wasting (%)", ylabel="actual wasting (%)")
    save(fig, "03_india_outlier")


# ---------------------------------------------------------------- fig 4
def fig_absolute_burden() -> None:
    df = pd.read_csv(TABLES / "absolute_burden.csv").head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 5.2))

    colors = [CRITICAL if c == "India" else BLUE for c in df.country_name]
    ax.barh(df.country_name, df.wasted_children_millions, color=colors, height=0.68)

    for _, r in df.iterrows():
        ax.text(r.wasted_children_millions + 0.35, r.country_name,
                f"{r.wasted_children_millions:.1f}M   ({r.share_of_global_pct:.1f}%)",
                va="center", fontsize=9.5,
                color=CRITICAL if r.country_name == "India" else INK2,
                fontweight="700" if r.country_name == "India" else "400")

    ax.grid(axis="x", zorder=0)
    ax.set_xlim(0, 26.5)
    style(ax, "More than 1 in 3 of the world's wasted children is Indian",
          "Children under 5 affected by wasting, millions · FAOSTAT latest available",
          xlabel="millions of children")
    save(fig, "04_absolute_burden")


# ---------------------------------------------------------------- fig 5
def fig_chain() -> None:
    df = pd.read_csv(TABLES / "intergenerational_chain.csv").sort_values("pearson_r")
    fig, ax = plt.subplots(figsize=(9, 4.8))

    ax.barh(df.link, df.pearson_r, color=BLUE, height=0.6)
    for _, r in df.iterrows():
        ax.text(r.pearson_r + 0.012, r.link, f"r = {r.pearson_r:+.3f}   (n={r.n})",
                va="center", fontsize=9, color=INK2)

    ax.grid(axis="x", zorder=0)
    ax.set_xlim(0, 1.0)
    style(ax, "Hunger is inherited: every link in the chain holds",
          "Pearson correlation between consecutive life stages · all p < 0.001",
          xlabel="correlation coefficient")
    save(fig, "05_intergenerational_chain")


# ---------------------------------------------------------------- fig 6
def fig_seasonality() -> None:
    # SQL Express intermittently times out on login; cache the query result so
    # the figure build never depends on the server being responsive.
    cache = TABLES / "india_seasonality_by_category.csv"
    if cache.exists():
        df = pd.read_csv(cache)
    else:
        q = """
        SELECT commodity_category, month_num, AVG(price_index) AS idx
        FROM dbo.vw_price_seasonality
        WHERE iso3='IND' AND [year]>=2005
          AND commodity_category IN ('cereals and tubers','pulses and nuts','vegetables and fruits')
        GROUP BY commodity_category, month_num
        """
        last: Exception | None = None
        for attempt in (1, 2, 3):
            try:
                df = pd.read_sql(q, create_engine(ENGINE_URL, connect_args={"timeout": 30}))
                df.to_csv(cache, index=False)
                break
            except Exception as exc:  # noqa: BLE001
                last = exc
                print(f"     sql attempt {attempt} timed out, retrying ...")
        else:
            raise RuntimeError(f"could not reach SQL Server after 3 attempts: {last}")

    piv = df.pivot(index="month_num", columns="commodity_category", values="idx") - 100

    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    fig, ax = plt.subplots(figsize=(9.4, 5.4))

    spec = [
        ("vegetables and fruits", ORANGE, "Vegetables & fruit"),
        ("pulses and nuts", AQUA, "Pulses & nuts"),
        ("cereals and tubers", BLUE, "Cereals & tubers"),
    ]
    for col, color, label in spec:
        if col not in piv.columns:
            continue
        ax.plot(piv.index, piv[col], color=color, lw=2, marker="o", ms=5,
                mec=SURFACE, mew=1.4, label=label, zorder=3)
        # direct label at the right edge - relief for the low-contrast aqua
        ax.text(12.22, piv[col].iloc[-1], label, color=color, fontsize=9.5,
                va="center", fontweight="600")

    ax.axhline(0, color=BASE, lw=1)
    ax.set_xticks(range(1, 13), months)
    ax.set_xlim(0.6, 14.6)
    ax.grid(axis="y", zorder=0)
    ax.legend(loc="upper left", fontsize=9.5)
    style(ax, "India stabilises calories and abandons nutrition",
          "Seasonal price deviation from each commodity's own long-run average · 2005-2026",
          ylabel="% above / below own average")
    footnote(fig,
             "Cereals barely move — PDS and procurement hold them steady. Vegetables swing 56 pp.\n"
             "In the lean season a poor family can still afford rice, and cannot afford vegetables.")
    save(fig, "06_india_seasonality")


# ---------------------------------------------------------------- fig 7
def fig_overperformers() -> None:
    df = pd.read_csv(TABLES / "overperformer_characteristics.csv")
    df = df[df.characteristic.isin([
        "anemia_women_nonpreg_pct", "anemia_pregnant_pct", "antenatal_care_pct",
        "female_literacy_pct", "poverty_215_pct", "animal_protein_share_pct",
        "women_married_by_18_pct", "exclusive_breastfeeding_pct",
    ])].copy()

    nice = {
        "anemia_women_nonpreg_pct": "Women anaemic (%)",
        "anemia_pregnant_pct": "Pregnant women anaemic (%)",
        "antenatal_care_pct": "Antenatal care (%)",
        "female_literacy_pct": "Female literacy (%)",
        "poverty_215_pct": "Poverty rate (%)",
        "animal_protein_share_pct": "Animal protein share (%)",
        "women_married_by_18_pct": "Married before 18 (%)",
        "exclusive_breastfeeding_pct": "Exclusively breastfed (%)",
    }
    df["label"] = df.characteristic.map(nice)
    df = df.sort_values("p_value", ascending=False)

    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    for _, r in df.iterrows():
        sig = r.p_value < 0.05
        lc = CRITICAL if sig else GRID
        ax.plot([r.over_performers, r.under_performers], [r.label, r.label],
                color=lc, lw=3 if sig else 2, zorder=2, solid_capstyle="round")
        ax.scatter([r.over_performers], [r.label], s=95, color=BLUE, ec=SURFACE, lw=1.6, zorder=4)
        ax.scatter([r.under_performers], [r.label], s=95, color=ORANGE, ec=SURFACE, lw=1.6, zorder=4)
        if sig:
            ax.text(max(r.over_performers, r.under_performers) + 2.6, r.label,
                    f"p={r.p_value:.4f}", va="center", fontsize=9,
                    color=CRITICAL, fontweight="700")

    ax.scatter([], [], s=95, color=BLUE, label="Over-performers (beat prediction)")
    ax.scatter([], [], s=95, color=ORANGE, label="Under-performers (worse than predicted)")
    ax.grid(axis="x", zorder=0)
    # legend below the axes - inside the plot it sat on top of the bottom data row
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=9.5)
    ax.set_xlim(0, 108)
    style(ax, "Only one thing separates countries that beat their odds: anaemia",
          "Group means · 13 of 15 characteristics show no significant difference",
          xlabel="value")
    save(fig, "07_overperformers")


# ---------------------------------------------------------------- fig 8
def fig_india_lifecourse() -> None:
    stages = [
        ("Girls married before 18", 25.3, 21.6, True),
        ("Adolescent births /1000", 14.4, 46.8, False),
        ("Women anaemic", 52.6, 25.7, True),
        ("Pregnant women anaemic", 46.9, 29.7, True),
        ("Antenatal care coverage", 79.3, 95.3, True),
        ("Babies born underweight", 27.4, 10.6, True),
        ("Exclusively breastfed 0-5m", 63.7, 42.8, False),
        ("Children wasted", 18.7, 3.5, True),
        ("Children stunted", 35.5, 14.1, True),
        ("Children anaemic", 53.4, 31.7, True),
    ]
    df = pd.DataFrame(stages, columns=["stage", "india", "world", "worse"])
    df["gap"] = df.india - df.world
    df = df.iloc[::-1]

    fig, ax = plt.subplots(figsize=(9.4, 5.8))
    colors = [CRITICAL if w else GOODTXT for w in df.worse]
    ax.barh(df.stage, df.gap, color=colors, height=0.66)

    for _, r in df.iterrows():
        off = 0.9 if r.gap >= 0 else -0.9
        ax.text(r.gap + off, r.stage, f"India {r.india:.1f}  vs world {r.world:.1f}",
                va="center", ha="left" if r.gap >= 0 else "right",
                fontsize=8.8, color=INK2)

    ax.axvline(0, color=BASE, lw=1)
    ax.grid(axis="x", zorder=0)
    # left margin widened: the longest negative bar's value label was running
    # into the y-axis category labels
    ax.set_xlim(-64, 44)
    style(ax, "India's life course: worse than the world median at 8 of 10 stages",
          "Gap vs world median · red = worse than median, green = better",
          xlabel="percentage points from world median")
    footnote(fig,
             "India does WELL on teen pregnancy and breastfeeding.\n"
             "It fails on women's own nutrition — and that is what reaches the child.")
    save(fig, "08_india_lifecourse")


def main() -> None:
    FIGS.mkdir(parents=True, exist_ok=True)
    print("Building figures ...")
    for fn in (fig_world_reversal, fig_different_drivers, fig_india_outlier,
               fig_absolute_burden, fig_chain, fig_seasonality,
               fig_overperformers, fig_india_lifecourse):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            print(f"  !! {fn.__name__} failed: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
