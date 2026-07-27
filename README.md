# The Hunger Atlas

### Why the world is solving the wrong hunger problem

An end-to-end data analytics project — **987,000 records**, **five public sources**,
**165 countries**, SQL Server, Python, Power BI, and an interactive website with an
AI that answers questions about its own findings.

## 🌍 &nbsp;[Open the live site → the-hunger-atlas.vercel.app](https://the-hunger-atlas.vercel.app)

[![Live site](https://img.shields.io/badge/Live-the--hunger--atlas.vercel.app-000000?logo=vercel&logoColor=white)](https://the-hunger-atlas.vercel.app)
[![Watch](https://img.shields.io/badge/Watch-7%3A19%20walkthrough-FF0000?logo=youtube&logoColor=white)](https://youtu.be/EuPPeJAjxm8)
[![AI](https://img.shields.io/badge/AI-Llama%203.3%20via%20Groq-F55036?logo=meta&logoColor=white)](https://console.groq.com)
[![Made with Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://python.org)
[![SQL Server](https://img.shields.io/badge/SQL%20Server-2022-CC2927?logo=microsoftsqlserver&logoColor=white)](https://www.microsoft.com/sql-server)
[![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com)
[![Licence: MIT](https://img.shields.io/badge/Licence-MIT-blue.svg)](LICENSE)

[![The Hunger Atlas](docs/images/01-overview.png)](https://the-hunger-atlas.vercel.app)

## 🎬 &nbsp;[Watch the walkthrough → youtu.be/EuPPeJAjxm8](https://youtu.be/EuPPeJAjxm8)

[![Watch the walkthrough — 7 minutes 19 seconds](docs/images/video-thumb.png)](https://youtu.be/EuPPeJAjxm8)

The whole story in 7 minutes: the contradiction, the analysis, every finding, and a live tour of
the site — country comparison, the globe, and the AI answering questions about its own results.

| | |
|---|---|
| **00:00** | The paradox — 19 countries with surplus food and starving children |
| **00:47** | What the site does |
| **01:16** | Two diseases, two causes |
| **02:29** | It's the mother, not the food |
| **04:11** | Poorer countries doing better |
| **05:44** | How it was built |
| **06:12** | Compare anything — and ask the AI |

<sub>Also in the repo: a [720p copy](docs/video/The-Hunger-Atlas.mp4), the
[slide deck](docs/video/video-slides.html) it was built from, the
[timed narration script](docs/video/VOICEOVER-SCRIPT.md), and
[`timeline.py`](docs/video/timeline.py) — the single source of truth that keeps picture and
voice in sync.</sub>

---

## 📘 &nbsp;Interview guide — 21 pages

[![Interview Guide PDF](docs/images/guide-thumb.png)](https://github.com/swastikaggarwal/The-Hunger-Atlas/blob/main/docs/The-Hunger-Atlas-Interview-Guide.pdf)

### 📄 &nbsp;[**Read the guide (PDF, 21 pages)**](https://github.com/swastikaggarwal/The-Hunger-Atlas/blob/main/docs/The-Hunger-Atlas-Interview-Guide.pdf)

Every technique with **what it is, why it was used here, and how to explain it out loud**:

| Section | Contents |
|---|---|
| **The pitch** | A 30-second version and the 7 beats of a 2-minute one |
| **Data sources** | All five, and *why* each — not just which |
| **Statistics** | OLS, standardised coefficients, VIF, residuals, region fixed effects, k-means, Welch's t-test, NTILE, population weighting |
| **SQL** | Every window function with what it was for, plus the hand-rolled Pearson correlation |
| **Data quality** | All nine problems with diagnosis and fix |
| **Findings** | All eleven, each with the numbers **and what they show** |
| **Recommendations** | Six, each traced to the finding it follows from |
| **Interview Q&A** | Eleven likely questions with written answers |
| **Weaknesses** | Six, with framing — say them *before* you're asked |
| **Key numbers** | Fifteen figures worth memorising |

[⬇ Direct download](https://raw.githubusercontent.com/swastikaggarwal/The-Hunger-Atlas/main/docs/The-Hunger-Atlas-Interview-Guide.pdf)

### Try it straight away

| Link | What it shows |
|---|---|
| [**Open on India**](https://the-hunger-atlas.vercel.app/?country=IND) | The country with 38% of the world's wasted children |
| [**Russia vs China**](https://the-hunger-atlas.vercel.app/?compare=RUS,CHN) | Side-by-side comparison with a written verdict |
| [**India vs Bangladesh**](https://the-hunger-atlas.vercel.app/?compare=IND,BGD) | The poorer country wins — and the page says why |
| [**Globe by women's anaemia**](https://the-hunger-atlas.vercel.app/?metric=anemia_women_nonpreg_pct) | The single strongest separator in the analysis |
| [**Ask it something**](https://the-hunger-atlas.vercel.app/?ask=why%20doesn%27t%20growing%20more%20food%20help) | *"Why doesn't growing more food help?"* |
| [**Public JSON API**](https://the-hunger-atlas.vercel.app/data/processed/globe_data.json) | 165 countries, CORS-enabled |

---

## Table of contents

1. [The problem](#1-the-problem)
2. [The questions we asked](#2-the-questions-we-asked)
3. [Data sources](#3-data-sources)
4. [The seven steps](#4-the-seven-steps-we-followed)
5. [Data quality — 9 issues found](#5-data-quality--nine-issues-found-and-fixed)
6. [Methods and techniques](#6-methods-and-techniques)
7. [The findings](#7-the-findings)
8. [The website and its features](#8-the-website)
9. [The AI layer](#9-the-ai-layer)
10. [What you can ask it](#10-what-you-can-ask-it)
11. [Testing](#11-testing--six-automated-suites)
12. [Repository layout](#12-repository-layout)
13. [Running it yourself](#13-running-it-yourself)
14. [Limitations](#14-limitations--stated-plainly)

---

## 1. The problem

Everyone assumes hunger means there isn't enough food. Grow more food, feed more
people. That assumption is behind most of how hunger policy is funded.

But two things are simultaneously true about India:

- It grows **more food than its people need to eat** — a genuine, growing surplus.
- It has **more malnourished children than any country on Earth**.

**If a country grows enough food, why are its children still starving?**

That contradiction is the entire project. Answering it properly meant separating
two things almost everyone treats as one:

| | **Stunting** | **Wasting** |
|---|---|---|
| Measure | Low height-for-age | Low weight-for-height |
| Meaning | Too short for their age | Too thin for their height |
| Timescale | Chronic — years of accumulated damage | Acute — recent and immediately dangerous |
| Reversible? | Largely not, after age two | Yes, with rapid intervention |

The project's central statistical result is that **these two respond to completely
different drivers** — and conflating them is why decades of policy have moved one
and not the other.

---

## 2. The questions we asked

We started from a vague topic and sharpened it into testable questions.

**Global**
1. How many people are undernourished, and is the world on track for SDG 2?
2. Which countries improved most, and which went backwards?
3. Is the Global Hunger Index measuring the right things?
4. Are there distinct *types* of hunger, or is it one spectrum?
5. Does food **production** predict hunger — or does distribution dominate?
6. Does economic growth reduce hunger, and where does it fail to?

**Demographic — the "at what age" question**
7. Which life stage is worst hit? Birth, 0–6 months, the weaning window, under-5, adolescence?
8. Is the first 1,000 days the real damage window?
9. Is there a gender gap, and does female literacy predict child nutrition better than GDP?
10. Does maternal nutrition explain child wasting better than household income?

**India-specific**
11. Why is India worse than countries far poorer than it?
12. Is there a lean season, and does it track the monsoon?
13. Does the food-grain surplus actually reach people?

**Decision-oriented**
14. Which lever produces the most improvement per rupee?
15. Which indicator is the best early-warning signal?

> Two of these were **abandoned** rather than fudged — see [Limitations](#14-limitations--stated-plainly).

---

## 3. Data sources

Every figure traces to one of these. All public, all free, all fetched
programmatically. **Nothing hand-entered, estimated, or synthetic.**

| # | Source | Records | Licence | Ingest script |
|---|---|---|---|---|
| 1 | [World Bank Open Data (WDI)](https://data.worldbank.org) | 236,600 | CC BY 4.0 | `src/ingest_worldbank.py` |
| 2 | [FAOSTAT — Food Security](https://www.fao.org/faostat/en/#data/FS) | 247,132 | CC BY 4.0 | `src/ingest_faostat.py` |
| 3 | [Our World in Data](https://ourworldindata.org) | 62,069 | CC BY 4.0 | `src/ingest_owid.py` |
| 4 | [WFP Food Prices via HDX](https://data.humdata.org/dataset/wfp-food-prices-for-india) | 494,948 | CC BY-IGO | `src/ingest_wfp.py` |
| 5 | [WFP HungerMap LIVE](https://hungermap.wfp.org) | 80 countries | WFP terms | `src/ingest_wfp.py` |
| 6 | [World Bank — maternal health](https://data.worldbank.org) | 54,080 | CC BY 4.0 | `src/ingest_maternal.py` |

### What each source uniquely contributes

**World Bank WDI** — the spine. The only place hunger *outcomes* and their economic
*drivers* sit on one identical `iso3 × year` grid, which is what makes regression possible.

**FAOSTAT** — taken **direct rather than via a republisher**, because it exposes things
nobody else does:
- Dietary energy **requirement** (so we can compute a true deficit, not just supply)
- **Sex-disaggregated** food insecurity — male vs female adults
- Consumption inequality (coefficient of variation)
- Caloric losses at retail — the distribution-waste angle

**Our World in Data** — a republisher, so primary attribution is recorded in
`data/raw/owid/PROVENANCE.csv`:

| Series | Primary source |
|---|---|
| Global Hunger Index | Welthungerhilfe & Concern Worldwide |
| Undernourishment | FAO — SOFI, SDG 2.1.1 |
| Calorie / protein supply | FAO Food Balance Sheets |
| Conflict deaths | UCDP Georeferenced Event Dataset |
| Disaster deaths | EM-DAT, CRED / UCLouvain |

**WFP food prices** — the only source with **within-year** granularity. Monthly retail
price per commodity per market, 7 countries, 1994–2026. India alone has 207,521 rows.

Full registry with volumes, endpoints and licences: **[docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)**

### The resulting tables

| Table | Grain | Rows |
|---|---|---|
| `master_panel.csv` | country × year | 5,819 × 106 columns |
| `fact_hunger` (SQL) | country × year × indicator | 262,784 |
| `fact_food_prices` (SQL) | market × commodity × month | 494,948 |
| `dim_country` / `dim_indicator` / `dim_commodity` / `dim_market` / `dim_year` | — | 233 / 75 / 224 / 549 / 26 |
| `globe_data.json` | country | 165 with geometry + facts |

---

## 4. The seven steps we followed

### Step 1 — Define the problem
Turn "hunger" into a falsifiable contradiction: surplus food alongside starving children.

### Step 2 — Gather data
One ingest script per source. Each saves **raw files before any transformation** as an
audit trail, paginates, retries, and rate-limits politely.

> A `_probe_sources.py` script tested every endpoint *before* any ingest code was
> written. Half of the first candidate URLs were dead. Ten minutes of probing saved
> building a pipeline against 404s.

### Step 3 — Clean errors
Nine distinct data-quality issues found and documented (below). Country identity
harmonised on `iso3`; FAO's UN M49 codes crosswalked; aggregates split from countries.

### Step 4 — Integrate
Merge into one analysis-ready panel keyed `iso3 × year`, plus **derived metrics that
exist in no source**:

```python
calorie_surplus_kcal   = des_kcal - avg_energy_req_kcal   # supply minus need
fi_gender_gap_pp       = fi_female_pct - fi_male_pct
animal_protein_share   = animal_protein_g / total_protein_g * 100
undernourished_people  = undernourishment_pct / 100 * population
```

> The interesting number is usually a **difference between two boring numbers**.

### Step 5 — Analyse
SQL for ranking and windowing; Python for regression, clustering and hypothesis tests.

> **Data collection was revisited mid-analysis.** When the first regressions pointed at
> maternal health, eight more maternal indicators were fetched — *after* the models, not
> speculatively up front. Let the analysis tell you what data you still need.

### Step 6 — Visualise
8 publication figures, an interactive globe with 7 dashboards, and a Power BI model.

### Step 7 — Interpret
Six recommendations, plus limitations stated without being asked.

---

## 5. Data quality — nine issues found and fixed

Documented at discovery, not swept away.

| # | Issue | Diagnosis | Treatment |
|---|---|---|---|
| 1 | Calorie data back to year **1274** | **Not an error.** OWID splices FAO (1961+) with historical reconstructions by economic historians. Different measurement regime. | Panel restricted to 2000–2025; never trend-mixed |
| 2 | Conflict deaths for **2026** | UCDP publishes preliminary year-to-date data. Plotted raw it looks like world conflict *collapsed* | Dropped |
| 3 | FAO **left-censors** small values as `<0.1`, `<2.5` | 3,287 values. Dropping them would delete every low-hunger country and bias every global comparison | Kept at upper bound + logged to `censored_observations.csv` |
| 4 | Nutrition surveys run every **3–5 years** | Stunting had 851 non-null of 6,890 rows | Carried forward max 6 years with an explicit `_age_yrs` flag. **Nothing interpolated** |
| 5 | FAO ships **UN M49 codes**, not ISO3 | Silent join failure | Crosswalked via `pycountry`; 43 unmatched written to disk |
| 6 | **Aggregates mixed with countries** | "World" and "South Asia" would double-count in any ranking | Split into a separate table |
| 7 | Bangladesh price dated **1900-08-15** | Source data-entry error | Dropped |
| 8 | FAO **3-year moving averages** | Intentional smoothing | Midpoint year + `year_label` retained so smoothing is never hidden |
| 9 | World Bank region names have **trailing whitespace** | `'Sub-Saharan Africa '` ≠ `'Sub-Saharan Africa'`. Any grouping silently returned **zero** rows | All text fields stripped at ingest — **90 region values affected** |

**The `_age_yrs` column is load-bearing.** India's 18.7% wasting is a **2020** survey.
Every table, chart and dashboard shows how old each number is.

---

## 6. Methods and techniques

### Statistical
| Technique | Where used |
|---|---|
| **Multivariate OLS**, standardised coefficients | 6 model specifications, so predictors on different scales compare directly |
| **VIF** multicollinearity checks | All under 4 (log GDP 3.57, sanitation 2.71, rural 1.87, birthweight 1.39) |
| **Residual analysis** | Ranking countries by actual − predicted wasting |
| **Region fixed effects** | Testing the South Asia penalty |
| **K-means clustering** (k=4, 8 features) | Hunger typologies |
| **Welch's t-test** | Unequal-variance group comparisons |
| **NTILE decile analysis** | Testing whether income explains outcomes |
| **Correlation chains** | Testing the intergenerational hypothesis link by link |
| **Population-weighted aggregation** | Region/continent roll-ups — an unweighted mean lets Bhutan count as much as India |

### SQL — Microsoft SQL Server 2022
Star schema, 5 dimensions, 2 fact tables at different grains, **757,732 rows**.

CTEs · `RANK()` · `ROW_NUMBER()` · `LAG()` · `FIRST_VALUE`/`LAST_VALUE` · `NTILE(10)` ·
`AVG() OVER (PARTITION BY)` · conditional-aggregation pivots · **Pearson correlation
computed in pure SQL with no statistics library**

See [`sql/03_analysis_queries.sql`](sql/03_analysis_queries.sql) — ten documented queries,
one per business question.

### Engineering
- Idempotent ingest with retry and rate limiting
- Analysis-driven data collection (Step 5 above)
- **Six automated test suites** run on every build
- Deep-linkable UI state (`?country=CHN`, `?compare=RUS,CHN`)

### Tools
`Python 3.14` · `pandas` · `numpy` · `statsmodels` · `scikit-learn` · `matplotlib` ·
`pycountry` · `pyodbc` / `SQLAlchemy` · **Microsoft SQL Server 2022 + T-SQL** ·
**Power BI** (40+ DAX measures) · **JavaScript** (Canvas globe + hand-built SVG charts,
**no chart library**) · **Groq / Llama 3.3** · Git

---

## 7. The findings

### ① Stunting and wasting are different diseases

Same four predictors, 125 countries, standardised OLS coefficients:

| Predictor | → **Stunting** | → **Wasting** |
|---|---|---|
| GDP per capita (log) | **−3.82** (p<0.01) | +0.48 **ns** (p=0.24) |
| Sanitation access | **−3.89** (p<0.01) | −0.31 **ns** (p=0.38) |
| Low birthweight | **+2.90** (p<0.01) | **+1.65** (p<0.01) |
| Rural population | +1.67 (p=0.05) | **+1.13** (p<0.01) |
| **R²** | **0.696** | 0.475 |

**Income and sanitation are highly significant for stunting and statistically invisible
for wasting.**

> Simple correlation showed sanitation at **r = −0.653** with wasting — decisive-looking.
> Controlling for income **kills it**. Sanitation was proxying for development. This is why
> bivariate correlations are hypotheses, not findings.

**India proves it:**

| | 2006 | 2020 | Change |
|---|---|---|---|
| GDP per capita (PPP) | $4,011 | $7,187 | **+79%** |
| Stunting | 47.8% | 35.5% | −26% |
| **Wasting** | **20.0%** | **18.7%** | **−7%** |

### ② Food production is statistically irrelevant

```
food_production_index    coef −0.235    p = 0.384   NOT SIGNIFICANT
bivariate correlation    r = −0.028                 effectively zero

baseline      adj R² = 0.458
+ production  adj R² = 0.445   ← the model gets WORSE
```

**20 countries** have a calorie surplus *and* wasting above 8%. India leads: **+327 kcal/day
surplus** (grown **8×** since 2015) with **18.7%** child wasting.

### ③ The cause is maternal nutrition

Adding maternal indicators lifts R² from 0.475 to **0.590** — and income vanishes:

| Predictor | Coefficient | p |
|---|---|---|
| **Anaemia in pregnancy** | **+1.687** | **<0.001** |
| **Low birthweight** | **+1.668** | **<0.001** |
| **GDP per capita** | +0.123 | **0.800** |

A clean dissociation: maternal anaemia drives **wasting** and not stunting; income drives
**stunting** and not wasting.

### ④ Hunger is inherited — every link holds (all p<0.001)

```
teen pregnancy   → maternal anaemia    r = +0.637
child marriage   → low birthweight     r = +0.512
maternal anaemia → low birthweight     r = +0.517
low birthweight  → child wasting       r = +0.622
child anaemia    → child wasting       r = +0.551
women anaemic    → children anaemic    r = +0.817   ← strongest in the project
```

**India's life course — worse than the world median at 8 of 10 stages:**

| Life stage | India | World median | |
|---|---|---|---|
| Adolescent births /1,000 | **14.4** | 46.8 | ✅ **much better** |
| Exclusively breastfed | **63.7%** | 42.8% | ✅ **better** |
| Women anaemic | **52.6%** | 25.7% | ❌ 2.0× |
| Babies born underweight | **27.4%** | 10.6% | ❌ 2.6× |
| Children wasted | 18.7% | 3.5% | ❌ 5.3× |

India does **well** on the two things most commonly blamed. It fails on **women's own
nutritional status**.

### ⑤ India is the world's largest unexplained case

```
actual 18.7%   predicted 10.8%   residual +7.9 pp   RANK #1 OF 125
```

Region controls lift R² 0.475 → 0.600. **South Asia carries a +2.88 pp penalty vs
Sub-Saharan Africa** (p=0.010) after controlling for income, sanitation, birthweight and
rural share — independently reproducing what the literature calls the **"Asian Enigma"**.

Meanwhile **Rwanda** records 1.1% actual against 4.6% predicted. So do Malawi, Lesotho,
Eswatini and Mozambique — all poorer than India.

### ⑥ Only anaemia separates winners from losers

Fifteen characteristics tested between over- and under-performers:

| Characteristic | Over | Under | p |
|---|---|---|---|
| **Women anaemic** | 22.2% | 32.3% | **0.0003** ✅ |
| **Anaemia in pregnancy** | 28.0% | 36.5% | **0.0024** ✅ |
| Female literacy | 85.0% | 75.0% | 0.081 ns |
| Poverty rate | 18.3% | 21.0% | 0.703 ns |
| Animal protein share | 43.8% | 43.9% | 0.992 ns |

**Thirteen of fifteen show no significant difference.** Only anaemia.

### ⑦ Anaemia is missing from the Global Hunger Index

| Model | R² |
|---|---|
| Baseline | 0.475 |
| + child anaemia | 0.528 (p=0.0002) |
| **+ women's anaemia** | **0.552** (p<0.0001) |

The GHI's four components omit a predictor worth **7.7% of extra explained variance**.

### ⑧ Seasonality confirms it independently

| Commodity group | Seasonal swing |
|---|---|
| Cereals & tubers | **~4 pp** — almost flat |
| **Vegetables & fruit** | **56 pp** (−28% Apr → +28% Nov) |
| Tomatoes | 91 pp |

India's PDS and procurement stabilise **cereals** and leave **vegetables** to the market.
In the lean season a poor family can still afford rice and **cannot afford vegetables**.

**Two completely independent analyses — a cross-country regression and a monthly price
series — converge on the same conclusion.** That convergence is the strongest evidence here.

### Scale, and why rates mislead

| | India | Next highest |
|---|---|---|
| **Wasted children** | **22.2 M — 38.3% of world total** | Nigeria 3.9 M |
| Stunted children | 37.4 M | Nigeria 11.4 M |
| **Anaemic women** | **203.5 M** | Pakistan 28.2 M (7.2×) |

By **rate** India ranks #2. By **headcount** it is #1 with 5.7× the runner-up.
**More than one in three of the world's wasted children is Indian** — and rate-based
rankings, which is how the GHI reports, conceal that completely.

### Four types of hunger (k-means, 128 countries)

| Cluster | n | Signature | Members |
|---|---|---|---|
| Post-transition | 76 | Low hunger, **26% adult obesity** | Malaysia, Thailand, Viet Nam |
| Chronic poverty | 25 | Stunting 31.5%, sanitation 29% | Niger, Chad, DR Congo |
| Conflict collapse | 2 | **Undernourishment 50.7%** | Somalia, CAR |
| **Enough food, wrong food** | 25 | Undernourishment 11.3%, wasting 8.5% | **India**, Bangladesh, Nigeria |

India is **not** in the poverty cluster and **not** in the conflict cluster.

### The six recommendations

1. **Stop treating hunger as a production problem** — food supply is uncorrelated with wasting.
2. **Target women before pregnancy, not children after birth.**
3. **Separate stunting policy from wasting policy** — they respond to different inputs.
4. **Extend price stabilisation beyond cereals.**
5. **Add anaemia to hunger indices.**
6. **Report headcounts alongside rates.**

Full write-up: **[docs/FINDINGS.md](docs/FINDINGS.md)**

---

## 8. The website

A single self-contained HTML file — **no build step, no CDN, no external requests**.
Works from `file://`, a local server, GitHub Pages or Vercel.

### Click any country

![Country selection](docs/images/02-country-china.png)

Click a country and the globe **stops spinning, flies to it and zooms** proportional to its
size. A cyan halo marks the selection. **Everything on the page rebuilds** — headline,
KPI tiles, readout panel, and every chart below.

### Compare anything

![Comparison](docs/images/03-compare.png)

```
compare russia and china        country vs country
asia vs china                   continent vs country
africa versus europe            continent vs continent
rich countries vs poor countries   income band vs band
```

Produces an 11-row side-by-side table with a **green ✓** on the better value, the world
median for scale, each side's hunger-type cluster and model residual — then a **written
verdict** that flags the interesting case automatically:

> Notably **Russian Federation** is richer ($42,358 vs $25,067) yet has **more** child
> wasting (3.3% vs 1.9%) — income is not what separates them.

Groups aggregate **population-weighted**, and the answer states the method and member count.

### Seven analytical dashboards

![Dashboards](docs/images/04-dashboards.png)

Four follow your selection, three are whole-analysis results and deliberately stay fixed —
each badged **`selected`** or **`global`** so you always know which.

Every chart carries a **"What this says"** conclusion written from the live data, plus its
own question box.

### Recolour the globe

![Metric switching](docs/images/07-metric-anaemia.png)

Nine indicators. Switching shows a toast with the selected country's value for that metric.

### Other features

| Feature | Detail |
|---|---|
| **Live charts** | Hover any point → it grows, a tooltip follows your cursor. 11px hit areas |
| **Click any point** | Explains that exact measure. On the scatter, clicking a dot selects that country |
| **Deep links** | `?country=CHN` · `?compare=RUS,CHN` · `?metric=stunting_u5_pct` · `?ask=...` |
| **Glossary** | Collapsible panel explaining pp, kcal/day, PPP $, r, p-value, wasting, stunting… |
| **Data freshness** | Every figure shows its measurement year; stale surveys get a warning chip |
| **Search** | Accepts short names — "Russia", "USA", "UK", "Burma" |
| **Themes** | Light and dark, both designed rather than inverted |
| **Accessibility** | Keyboard focus states, `aria-live` regions, `prefers-reduced-motion` |

---

## 9. The AI layer

![Ask the project](docs/images/05-ask-project.png)

Same architecture as a persona-stuffed system prompt (the poulos.co pattern), **not vector RAG**:

```
user asks a question
      │
      ├─ POST /api/chat ──► Groq (llama-3.3-70b-versatile) ──► answer
      │        │                key lives in a Vercel env var, never in the page
      │        └─ 404 / 503 / timeout / no key
      │                    │
      └────────────────────┴──► js/knowledge.js ──► answer
```

| File | Role |
|---|---|
| `knowledge/hunger-atlas.md` | The AI's source of truth — 23 KB covering every finding, source, method and limitation |
| `api/chat.js` | Groq serverless function. Temperature 0.2, instructed never to invent a statistic |
| `js/chat.js` | Tries the backend once per session, falls back permanently on failure |
| `js/knowledge.js` | Offline responder — 20 topic chunks, ~250 topic words, 17 glossary terms, country aliases |

**The fallback is not a degraded mode.** It is why the page never appears broken: with no
backend at all it still answers every anticipated question, switches countries, and runs
comparisons. Deploying only upgrades free-text understanding.

**Country detection always runs locally**, because switching the globe is a UI action that
shouldn't depend on a network round-trip or on the model behaving.

### How it was "trained"

A rule-based responder is trained by writing a realistic test set and fixing what misses.
[`src/train_knowledge.js`](src/train_knowledge.js) holds **194 real phrasings**:

```
1. INTENT ROUTING    132/132   every phrasing of every question
2. GLOSSARY           16/16    pp, r², p-value, wasting, stunting…
3. COUNTRY ROUTING    29/29    including short names and aliases
3b. COMPARISONS       12/12    two-entity comparisons
4. HONEST REFUSAL      5/5     declines instead of inventing

SCORE: 194/194 = 100.0%
```

It started at **76.4%**. The failures were structural — phrase matching alone meant
`"what is the project all about"` scored zero. Word-level scoring fixed it, and the harness
keeps it fixed.

---

## 10. What you can ask it

![Continent comparison](docs/images/06-ask-compare.png)

### About the project
```
What is this project about?          What techniques did you use?
What did you find?                   What are the data sources?
Explain it simply                    What steps did you follow?
What are the limitations?            What data quality problems did you hit?
Is this causal?                      What should be done about it?
```

### About the findings
```
Why doesn't growing more food help?  What actually causes child wasting?
Is hunger inherited?                 Which countries beat their odds?
Is the Global Hunger Index wrong?    Which season is worst?
Are there types of hunger?           How many children are affected?
```

### About any country — naming one switches the whole page
```
Tell me about Kenya                  How is Nigeria doing?
What about Russia?                   Show me America
Why is India the worst?              How is Rwanda doing so well?
```

### Comparisons
```
compare russia and china             india versus bangladesh
asia vs europe                       africa versus europe
asia vs china                        rich countries vs poor countries
how do vietnam and laos stack up     which is better india or china
```

### Definitions
```
What does pp mean?    What is r squared?    What is wasting?
What is a p-value?    What is a residual?   What does PPP mean?
```

### Per-chart questions
Every dashboard has its own box, answering **in place**:
```
Why did stunting fall but not wasting?    Which season hits hardest?
Why does anaemia matter so much?          What caused the reversal after 2017?
```

**And it refuses to make things up.** Ask something outside the project and it says so —
that behaviour is asserted in the test suite.

---

## 11. Testing — six automated suites

| Suite | What it guards |
|---|---|
| `test_globe.js` | Executes the page against a DOM shim. Any element requested but missing is a hard fail |
| `verify_sync.js` | **All 165 countries** — does every region rebuild, do printed numbers match source, do any labels overlap |
| `verify_compare.js` | Comparison rebuilds the **charts**, not just the text |
| `verify_groups.js` | Continents/regions, population weighting, conclusion on every card |
| `verify_globe_geometry.js` | Globe horizon rendering across 120 rotations |
| `train_knowledge.js` | 194 question phrasings |

```
training       194/194 = 100%
smoke          PASS
165 countries  0 sync issues · 0 data mismatches · 0 label overlaps (13,910 positions)
comparison     PASS
groups         PASS
geometry       PASS — worst point-to-point jump 41px (was 302px)
```

**Every suite exists because something broke.** A missing `<datalist>` once blanked the
entire page; `node --check` passed it because the error was at runtime, not syntax. The
smoke test was written that day.

---

## 12. Repository layout

```
The-Hunger-Atlas/
├── index.html                  the website — self-contained, GitHub Pages entry point
├── api/chat.js                 Groq backend (Vercel serverless)
├── js/
│   ├── knowledge.js            offline responder
│   └── chat.js                 API-or-fallback orchestration
├── knowledge/hunger-atlas.md   the AI's source of truth
├── data/processed/
│   └── globe_data.json         165 countries — also a public JSON endpoint
├── src/                        the entire pipeline
│   ├── ingest_*.py             one per data source
│   ├── clean_integrate.py      harmonise, de-censor, carry-forward
│   ├── build_sql.py            star schema loader
│   ├── analyze_*.py            regression, clustering, residuals, seasonality
│   ├── make_figures.py         8 publication charts
│   ├── build_globe*.py         website build
│   └── *test*.js / verify_*.js six test suites
├── sql/
│   ├── 01_schema.sql           star schema DDL
│   ├── 02_views.sql            analytical views
│   └── 03_analysis_queries.sql 10 documented queries
├── powerbi/
│   ├── DAX_MEASURES.txt        40+ measures
│   ├── SETUP_GUIDE.md          click-by-click
│   └── hunger_theme.json       matching theme
├── docs/
│   ├── FINDINGS.md             full written analysis
│   ├── DATA_SOURCES.md         provenance registry
│   ├── GITHUB_SETUP.md         hosting
│   └── images/                 screenshots
└── outputs/
    ├── figures/                8 PNGs
    └── tables/                 28 result tables
```

---

## 13. Running it yourself

### Just the website
Open `index.html`. That's it — no server, no build, no dependencies.

### The full pipeline

```bash
pip install pandas numpy matplotlib seaborn statsmodels scikit-learn \
            openpyxl requests pycountry pyodbc sqlalchemy

cd src
python ingest_worldbank.py     # 182k rows
python ingest_owid.py          #  62k rows
python ingest_faostat.py       # 247k rows
python ingest_wfp.py           # 495k rows
python ingest_maternal.py      #  54k rows

python clean_integrate.py      # → master_panel.csv
python build_sql.py            # → SQL Server (needs MSSQL$SQLEXPRESS running)
python run_sql_analysis.py     # → 10 query result sets

python analyze_drivers.py      # regression + clustering
python analyze_enigma.py       # residuals + region effects
python analyze_deep.py         # burden, life course, over-performers
python analyze_seasonality.py  # monthly prices

python make_figures.py         # → 8 PNGs
python build_globe_data.py     # → globe payload
python build_globe.py          # → index.html

node test_globe.js ../outputs/hunger_atlas.html
node verify_sync.js && node verify_compare.js && node verify_groups.js
node train_knowledge.js
```

Everything except `build_sql.py` and `run_sql_analysis.py` runs without SQL Server.

### Deployment

Already live at **[the-hunger-atlas.vercel.app](https://the-hunger-atlas.vercel.app)** —
Vercel Hobby tier, with `api/chat.js` running as a serverless function and `GROQ_API_KEY`
held as an environment variable. Every push to `main` redeploys automatically.

Verified end to end:

```
site          200 · 791,260 bytes · charset ok · no encoding corruption
data endpoint 200 · 626,005 bytes · CORS-enabled
AI backend    200 · llama-3.3-70b-versatile responding from knowledge/hunger-atlas.md
```

Total running cost: **₹0** — Groq free tier plus Vercel Hobby.

To deploy your own copy, see **[DEPLOY.md](DEPLOY.md)**.

---

## 14. Limitations — stated plainly

- **Correlational, not causal.** Strong association under extensive controls, but
  establishing cause requires trials, not a panel.
- **Cross-sectional** main models — one observation per country, its most recent real
  survey — so cohort and period effects can't be separated.
- **n varies 88–162** by specification because of complete-case analysis. Each model
  reports its own n.
- **Survey cadence.** India's 18.7% is a **2020** survey — the newest measurement that
  exists, not a 2025 reading. Every figure carries its year.
- **Seasonality covers 7 countries** — enough to describe India, **not** enough for a
  cross-country causal test, so none is claimed.
- **Two hypotheses were abandoned rather than fudged:**
  - Whether India's wasting is inflated by **survey timing** — fieldwork dates aren't
    available for 125 countries, and DHS/MICS surveys deliberately span seasons.
  - Whether **seasonal price swings cause wasting** cross-nationally — n=7 is meaningless.

---

## Licence

Code: [MIT](LICENSE). Data keeps its own licences — CC BY 4.0 (World Bank, FAOSTAT, OWID)
and CC BY-IGO (WFP). Attribution details in [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

---

<sub>Built with Claude Code. Analysis, database, figures, website and AI layer generated
end-to-end; Power BI report assembled from the supplied schema, measures and guide.</sub>
