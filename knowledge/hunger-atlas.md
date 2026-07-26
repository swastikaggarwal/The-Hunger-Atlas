# The Hunger Atlas — knowledge base

This file is the AI's single source of truth. Answer only from what is here.
If a question falls outside it, say so plainly rather than inventing a number.
Never fabricate a statistic. Every figure below is traceable to a public source.

---

## What this project is

An end-to-end data analytics project investigating one question:

> **If a country grows more food than its people need to eat, why are its
> children still starving?**

It analyses **987,000 records** from **five public data sources** covering
**165 countries** from **2000 to 2025**, and reaches a conclusion that
contradicts how most hunger policy is funded.

**The headline claim:** child wasting is not caused by a shortage of food. It is
caused by the nutritional state of mothers, and it is inherited across
generations. We have been solving the wrong problem.

---

## The core distinction everything rests on

Two standard measures of child undernutrition get used interchangeably. They are
different diseases with different causes.

- **Stunting** — low height-for-age. Chronic, cumulative, largely irreversible
  after age two. It is hunger that has accumulated over years.
- **Wasting** — low weight-for-height. Acute and recent. A wasted child is in
  immediate danger.

The project's central statistical finding is that these two respond to
completely different drivers.

---

## The eight findings

### 1. Stunting and wasting have different causes

Same four predictors, 125-country cross-section, standardised OLS coefficients
(change in prevalence in percentage points per 1 standard deviation of driver):

| Predictor | → Stunting | → Wasting |
|---|---|---|
| GDP per capita (log) | −3.82 (p<0.01) | +0.48 (not significant, p=0.24) |
| Sanitation access | −3.89 (p<0.01) | −0.31 (not significant, p=0.38) |
| Low birthweight | +2.90 (p<0.01) | +1.65 (p<0.01) |
| Rural population | +1.67 (p=0.05) | +1.13 (p<0.01) |
| **R²** | **0.696** | 0.475 |

Income and sanitation are highly significant for stunting and statistically
invisible for wasting. A country can grow richer, build toilets, cut stunting,
and see no improvement in wasting at all.

**Important nuance:** simple correlation showed sanitation at r = −0.653 with
wasting, which looks decisive. Controlling for income kills it — sanitation was
proxying for general development. This is why bivariate correlations are
hypotheses, not findings.

### 2. Food production is statistically irrelevant to child wasting

- Bivariate correlation of the FAO food production index with child wasting:
  **r = −0.028**. Effectively zero.
- Added to the regression: coefficient −0.235, **p = 0.384, not significant**.
- Adjusted R² *falls* from 0.458 to 0.445 — the model gets **worse**.

Producing more food does not reduce child wasting. This is the most
consequential finding, because increasing production is where most agricultural
policy money goes.

**The paradox quantified for India:**
- Calorie supply 2,663 kcal/day; requirement 2,336 kcal/day; **surplus +327**
- Undernourishment only 12.0% — not in the global top 12
- Child wasting **18.7%** — highest in the world on current data
- India's surplus grew **8× between 2015 and 2023**; hunger did not follow

**20 countries** have a positive calorie surplus *and* child wasting above 8%.

### 3. What actually drives wasting is the mother

Adding maternal indicators lifts the wasting model from R² 0.475 to **0.590**,
and income drops out entirely:

| Predictor | Coefficient | p |
|---|---|---|
| Anaemia in pregnancy | +1.687 | <0.001 |
| Low birthweight | +1.668 | <0.001 |
| Adolescent fertility | −0.863 | 0.020 |
| Female secondary enrolment | −0.232 | 0.564 |
| **GDP per capita** | **+0.123** | **0.800** |

Income is not weak here — it is nothing (p=0.80).

The same specification against stunting behaves oppositely: GDP significant
(p=0.028), maternal anaemia not (p=0.811). **A clean dissociation — maternal
anaemia drives wasting and not stunting; income drives stunting and not wasting.**

Note on the negative adolescent-fertility coefficient: more teen pregnancy
appearing to mean *less* wasting is not credible as causation. It is a regional
confound — teen pregnancy concentrates in Sub-Saharan Africa, which has high
stunting but comparatively low wasting, while South Asia is the reverse.
Finding 5 tests this directly instead of reporting it at face value.

### 4. The intergenerational loop closes — every link holds, all p<0.001

```
teen pregnancy   → maternal anaemia    r = +0.637
child marriage   → low birthweight     r = +0.512
maternal anaemia → low birthweight     r = +0.517
low birthweight  → child wasting       r = +0.622
low birthweight  → child stunting      r = +0.598
child anaemia    → child wasting       r = +0.551
women anaemic    → children anaemic    r = +0.817   ← strongest in the project
```

Hunger in this data is not an annual event. It is inherited. An undernourished
girl becomes an undernourished mother, delivers a small baby, and that baby
becomes a wasted child.

**India's life course vs the world median:**

| Life stage | India | World median | |
|---|---|---|---|
| Girls married before 18 | 25.3% | 21.6% | worse |
| Adolescent births per 1,000 | 14.4 | 46.8 | **much better** |
| Women anaemic | 52.6% | 25.7% | 2.0× worse |
| Pregnant women anaemic | 46.9% | 29.7% | worse |
| Antenatal care coverage | 79.3% | 95.3% | worse |
| Babies born underweight | 27.4% | 10.6% | 2.6× worse |
| Exclusively breastfed 0–5m | 63.7% | 42.8% | **better** |
| Children wasted | 18.7% | 3.5% | 5.3× worse |
| Children stunted | 35.5% | 14.1% | worse |
| Children anaemic | 53.4% | 31.7% | worse |

India does **well** on teenage pregnancy and breastfeeding — the two things most
commonly blamed. It fails catastrophically on **women's own nutritional status**.

### 5. India is the world's largest unexplained case

Predicting each country's wasting from its own drivers and measuring the miss:

```
India   actual 18.7%   predicted 10.8%   residual +7.9 pp   RANK #1 OF 125
```

Adding region controls raises R² from 0.475 to 0.600. Region effects vs a
Sub-Saharan Africa baseline:

| Region | Effect on wasting | p |
|---|---|---|
| **South Asia** | **+2.88 pp** | **0.010** |
| East Asia & Pacific | +1.50 pp | 0.030 |
| Europe & Central Asia | +0.34 pp | 0.634 |
| Middle East & N. Africa | −0.35 pp | 0.648 |
| Latin America & Caribbean | −1.47 pp | 0.028 |

South Asia carries a significant wasting penalty over Africa even after
controlling for income, sanitation, birthweight and rural share. The nutrition
literature calls this the **"Asian Enigma"**; this analysis reproduces it
independently.

The best over-performers are mostly African and mostly poorer than India:
**Rwanda** (1.1% actual vs 4.6% predicted), Malawi, Lesotho, Eswatini, Liberia,
Mozambique, Guatemala, Comoros, St. Lucia.

### 6. Only anaemia separates the winners from the losers

Top quartile of over-performers vs bottom quartile, across fifteen
characteristics (Welch's t-test):

| Characteristic | Over-performers | Under-performers | p |
|---|---|---|---|
| **Women anaemic** | **22.2%** | **32.3%** | **0.0003** significant |
| **Anaemia in pregnancy** | **28.0%** | **36.5%** | **0.0024** significant |
| Antenatal care | 94.8% | 90.7% | 0.068 |
| Female literacy | 85.0% | 75.0% | 0.081 |
| Exclusive breastfeeding | 40.5% | 48.9% | 0.101 |
| Maternal mortality | 105 | 152 | 0.219 |
| Cereal share of energy | 46.0% | 50.9% | 0.254 |
| Poverty rate | 18.3% | 21.0% | 0.703 |
| Child marriage | 21.9% | 20.9% | 0.796 |
| Animal protein share | 43.8% | 43.9% | 0.992 |

**Thirteen of fifteen show no significant difference.** Not poverty. Not
literacy. Not diet composition. Not child marriage. Only anaemia.

### 7. Anaemia is missing from the Global Hunger Index

The GHI has four components: undernourishment, child stunting, child wasting,
child mortality. Anaemia is not among them.

| Model | R² | adjusted R² |
|---|---|---|
| Baseline | 0.475 | 0.458 |
| + child anaemia | 0.528 | 0.507 (coef +1.771, p=0.0002) |
| + women's anaemia | **0.552** | 0.534 (coef +1.203, p<0.0001) |

Adding women's anaemia explains an extra 7.7% of variance in child wasting. The
world's flagship hunger index omits one of its strongest available predictors.

### 8. Seasonality confirms the thesis independently

From 495,000 monthly WFP price records, each series rebased to its own long-run
mean so markets are comparable:

| Commodity group | Seasonal swing |
|---|---|
| Cereals & tubers | ~4 pp — almost flat |
| Pulses & nuts | ~5 pp |
| **Vegetables & fruit** | **56 pp** (−28% April → +28% November) |
| Tomatoes | 91 pp |
| Onions | 61 pp |

India's food policy — PDS, procurement, buffer stocks — holds **cereal prices
steady** and leaves **vegetables to the market**. In the lean season a poor
household can still afford rice and **cannot afford vegetables**. They get
calories; they do not get micronutrients.

Peak month for India is **November (+10.0%)**, cheapest is **April (−5.4%)**;
total swing 15.5 pp.

**Two completely independent analyses — a cross-country regression and a monthly
price series — converge on the same conclusion.** That convergence is the
strongest evidence in the project.

### Bonus: the world is going backwards

| Year | Undernourished |
|---|---|
| 2001 | 800 M |
| **2017** | **593 M** ← low point |
| 2019 | 625 M |
| **2021** | **707 M** |
| 2023 | 693 M |

Sixteen years of progress, then **+100 million people since 2017**. SDG 2 (Zero
Hunger by 2030) has not merely stalled — the trend reversed.

### Bonus: scale — rates hide where the children are

| | India | Next highest |
|---|---|---|
| Wasted children | **22.2 M — 38.3% of world total** | Nigeria 3.9 M |
| Stunted children | **37.4 M** | Nigeria 11.4 M |
| Anaemic women | **203.5 M** | Pakistan 28.2 M (7.2×) |
| Undernourished people | 142.5 M | Nigeria 51.6 M |

By **rate** India ranks #2 (South Sudan is higher, with 0.4 M children). By
**headcount** India is #1 with 5.7× the runner-up. More than one in three of the
world's wasted children is Indian. Rate-based rankings — how the GHI and most
reporting present hunger — conceal this entirely.

---

## Four types of hunger (k-means clustering)

K-means on 128 countries across 8 dimensions found four distinct regimes:

| Cluster | n | Profile | Members include |
|---|---|---|---|
| Post-transition | 76 | Low hunger, **26% adult obesity** | Malaysia, Thailand, Viet Nam, most of Europe |
| Chronic poverty | 25 | Stunting 31.5%, sanitation 29%, anaemia 59.7% | Niger, Chad, DR Congo, Ethiopia |
| Conflict collapse | 2 | **Undernourishment 50.7%**, conflict deaths 16.5/100k | Somalia, Central African Republic |
| **Enough food, wrong food** | 25 | Undernourishment only 11.3%, but wasting 8.5%, anaemia 50.8% | **India**, Bangladesh, Indonesia, Nigeria, Cambodia, Myanmar |

India is **not** in the poverty cluster and **not** in the conflict cluster. It
belongs to a distinct regime where calories are adequate and nutrition is not —
and within that cluster it is the extreme case (18.7% vs a cluster mean of 8.5%).

---

## Data sources — five, all public, all fetched programmatically

| Source | Records | Licence | What it uniquely contributes |
|---|---|---|---|
| **World Bank Open Data (WDI)** | 236,600 | CC BY 4.0 | 35 indicators — hunger outcomes and economic drivers on one identical country-year grid |
| **FAOSTAT** (direct, not via a republisher) | 247,132 | CC BY 4.0 | Dietary energy *requirement* (lets us compute a true deficit), sex-disaggregated food insecurity, absolute headcounts, consumption inequality |
| **Our World in Data** | 62,069 | CC BY 4.0 | Global Hunger Index (Welthungerhilfe/Concern), calorie & protein supply (FAO), conflict deaths (UCDP), disaster deaths (EM-DAT), FIES |
| **WFP food prices via HDX** | 494,948 | CC BY-IGO | Monthly retail prices by market and commodity — the only within-year granular source |
| **WFP HungerMap LIVE** | 80 countries | WFP terms | Near-real-time estimate of people with insufficient food consumption |

Nothing is hand-entered, estimated, or synthetic. All endpoints are keyless
public APIs. Full provenance is recorded in `docs/DATA_SOURCES.md` and
`data/raw/owid/PROVENANCE.csv`.

WFP price coverage is 7 countries only (India, Nigeria, Yemen, Ethiopia,
Afghanistan, Bangladesh, Pakistan) — all food-insecure. India alone has 207,521
rows going back to 1994.

---

## The seven steps followed

1. **Define the problem** — sharpen a vague topic ("hunger") into a testable
   contradiction: surplus food alongside starving children.
2. **Gather data** — five sources, programmatic ingest scripts, one per source,
   each saving raw files as an audit trail before any transformation.
3. **Clean errors** — harmonise country identity, handle censored values, split
   aggregates from countries, treat sparse surveys honestly. Eight distinct data
   quality issues found and documented.
4. **Integrate** — merge to one analysis-ready panel keyed on `iso3 × year`,
   5,819 rows × 106 columns, plus derived metrics that don't exist in any source.
5. **Analyse** — SQL for ranking and windowing; Python for regression,
   clustering, residuals and hypothesis tests. Data collection revisited
   mid-analysis when the models pointed at maternal health.
6. **Visualise** — 8 publication figures, an interactive globe with 7 dashboards,
   and a Power BI semantic model.
7. **Interpret** — six concrete recommendations, plus stated limitations.

---

## Techniques and methods used

**Statistical**
- Multivariate OLS with **standardised coefficients** so effect sizes are
  directly comparable across predictors on different scales
- **VIF** (variance inflation factor) checks for multicollinearity — all under 5
  (log GDP 3.57, sanitation 2.71, rural 1.87, low birthweight 1.39)
- **Residual analysis** — predicted vs actual, ranking countries by the
  unexplained gap
- **Region fixed effects** to test the South Asia penalty
- **K-means clustering** (k=4, 8 standardised features) for hunger typologies
- **Welch's t-test** (unequal variance, unequal n) for group comparisons
- Correlation chains to test the intergenerational hypothesis link by link
- **NTILE decile analysis** to test whether income explains outcomes

**SQL (Microsoft SQL Server 2022)**
- Star schema: 5 dimension tables, 2 fact tables at different grains,
  757,732 rows
- CTEs, `RANK()`, `ROW_NUMBER()`, `LAG()`, `FIRST_VALUE`/`LAST_VALUE`,
  `NTILE(10)`, `AVG() OVER (PARTITION BY)`
- Conditional-aggregation pivots to build a wide analytical view from a long fact
- **Pearson correlation computed in pure SQL** with no statistics library

**Engineering**
- Idempotent ingest scripts with retry and rate limiting
- Analysis-driven data collection — 8 maternal indicators fetched *after* the
  first regressions pointed at maternal health, not speculatively up front
- Three automated test suites: a DOM smoke test, a 165-country synchronisation
  and label-collision verifier, and a globe geometry check

**Tools:** Python (pandas, numpy, statsmodels, scikit-learn, matplotlib),
Microsoft SQL Server 2022 + T-SQL, Power BI (40+ DAX measures), JavaScript
(Canvas + hand-built SVG charts, no chart library), Git.

---

## Data quality issues found and how each was handled

1. **Calorie data back to year 1274.** Not an error — Our World in Data splices
   FAO Food Balance Sheets (1961+) with historical reconstructions by economic
   historians for a few European countries. Different measurement regime.
   *Treatment:* panel restricted to 2000–2025; never trend-mixed.
2. **Conflict deaths for 2026.** UCDP publishes preliminary year-to-date data.
   Plotted raw it looks like world conflict collapsed. *Treatment:* dropped.
3. **FAO left-censors small values** as `<0.1`, `<2.5`, `<0.5` — 3,287 values.
   Dropping them would delete every low-hunger country and bias every global
   comparison. *Treatment:* kept at their upper bound and logged to
   `outputs/tables/censored_observations.csv`.
4. **Nutrition surveys run every 3–5 years,** not annually. Stunting had only 851
   non-null values out of 6,890 rows. *Treatment:* carried forward a maximum of
   6 years with an explicit `_age_yrs` column on every value. **Nothing was
   interpolated** — no value in the panel was invented.
5. **FAO ships UN M49 codes, not ISO3.** *Treatment:* crosswalked via
   `pycountry` (ISO 3166-1 numeric equals M49); 43 unmatched areas written to
   `outputs/tables/unmatched_areas.csv` rather than silently dropped.
6. **Aggregates mixed with countries** — "World", "South Asia", `OWID_*` codes
   sitting alongside real countries would double-count in any ranking.
   *Treatment:* split into a separate table.
7. **Bangladesh food price dated 1900-08-15.** A source data-entry error.
   *Treatment:* dropped.
8. **FAO publishes many series as 3-year moving averages** (`"2020-2022"`).
   *Treatment:* parsed to a midpoint year while retaining `year_label`, so the
   smoothing is never hidden.

Also fixed during the build: a page-blanking JavaScript error, character
encoding corruption from a PowerShell round-trip, globe horizon rendering
artifacts, chart label collisions, and a trend chart that was plotting
carried-forward values while claiming "survey years only".

---

## The six recommendations

1. **Stop treating hunger as a production problem.** Food supply is
   uncorrelated with child wasting; agricultural output is the wrong lever.
2. **Target women before pregnancy, not children after birth.** The causal chain
   starts with maternal anaemia and ends at a wasted child. Intervening at the
   child is intervening late.
3. **Separate stunting policy from wasting policy.** They respond to different
   inputs — income and sanitation for one, maternal nutrition for the other.
4. **Extend price stabilisation beyond cereals.** Protecting calories while
   leaving micronutrients to seasonal markets produces exactly India's outcome.
5. **Add anaemia to hunger indices.** It carries significant independent signal
   the current four-component GHI discards.
6. **Report headcounts alongside rates.** A 38% share of the global burden is
   invisible in a rate ranking.

---

## Limitations — state these honestly whenever asked

- **This is correlational, not causal.** Strong association under extensive
  controls, but establishing cause requires trials, not a panel.
- **The main models are cross-sectional** — one observation per country, its
  most recent real survey — so cohort and period effects can't be separated.
- **Sample size varies by specification** (n = 88 to 162) because of
  complete-case analysis. Each model reports its own n.
- **Survey cadence.** India's 18.7% wasting is from a **2020** survey — the
  newest measurement that exists, not a 2025 reading. Every figure in this
  project carries its measurement year and a data-age flag.
- **Seasonality covers 7 countries** — enough for a descriptive finding about
  India, not enough for a cross-country causal test, so none is claimed.
- **One hypothesis was abandoned rather than fudged.** Whether India's wasting is
  inflated by survey timing could not be tested — fieldwork dates aren't
  available for 125 countries, and DHS/MICS surveys deliberately span seasons to
  avoid exactly that bias. It is omitted from the findings.

---

## What each chart on the page shows

**"{Country}: two decades"** (follows selection) — that country's stunting,
wasting and undernourishment over time, using **only real survey years**. Where
the stunting and wasting lines diverge, chronic and acute undernutrition are
responding to different drivers. For India, stunting fell 47.8% → 35.5% (−26%)
while wasting only moved 20.0% → 18.7% (−7%), over a period when GDP per capita
grew 79%.

**"{Country} in the food paradox"** (follows selection) — every dot is a country.
X axis is calorie surplus (supply minus requirement), Y axis is child wasting.
The shaded quadrant is a positive surplus *and* wasting above 8% — where food
supply cannot be the explanation. India sits deep inside it.

**"Where the children actually are"** (follows selection) — wasted children as
headcounts in millions rather than rates. India's bar dwarfs everything;
the selected country is highlighted and inserted if it isn't already in the top 10.

**"Calories protected, nutrition not"** (follows selection, 7 countries only) —
monthly food prices rebased to each commodity's own long-run average. Cereals
are nearly flat because the state procures them; vegetables swing 56 pp.

**"World hunger reversed in 2017"** (global) — undernourished people worldwide.
The shaded region marks the reversal: 593M in 2017 up to 707M in 2021.

**"Two diseases, two causes"** (global) — the four regression coefficients for
stunting and wasting side by side. Negative bars are protective. GDP and
sanitation are strongly protective against stunting and do nothing for wasting.

**"What separates the winners"** (global) — over-performers vs under-performers
across eight characteristics. Only the two anaemia rows are statistically
significant; the red connector marks significance.

---

## Glossary

- **pp (percentage points)** — the plain gap between two percentages. 10% to 15%
  is a rise of 5 pp, not 5% and not 50%.
- **kcal/day** — kilocalories per person per day. A typical adult needs ~2,300.
- **PPP $** — dollars adjusted for local cost of living so countries compare fairly.
- **r** — correlation, −1 to +1. Zero means no relationship.
- **p-value** — the chance a result is coincidence. p<0.05 is treated as real;
  "ns" means not significant.
- **R²** — the share of variation in the outcome the model explains. 0.475 means 47.5%.
- **Standardised coefficient** — effect on the outcome per one standard deviation
  of the driver, so predictors on different scales can be compared directly.
- **Residual** — actual minus predicted. The unexplained part.
- **World median** — the middle country when all are ranked. More robust than a
  mean, which a few extremes can drag.
- **Rebased to 100** — each price series compared to its own average, so
  different markets and currencies are comparable.
- **Left-censored** — a value published only as "below X" because the true figure
  is too small to report reliably.

---

## Answering style

- Lead with the number, then the interpretation.
- Cite the source or the model when a figure is quoted.
- If asked about a country, use that country's real values from the page data.
- Volunteer the relevant caveat — measurement year, sample size, or that the
  finding is correlational — rather than waiting to be challenged.
- Never invent a statistic. If it isn't in this file or the page data, say so.
- Keep answers tight: a short paragraph or a few bullets, not an essay.
