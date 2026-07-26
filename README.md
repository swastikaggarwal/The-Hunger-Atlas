# The Hunger Atlas

**If a country grows more food than its people need, why are its children still starving?**

An end-to-end data analytics project on global hunger — 987,000 records, five public
sources, SQL Server, Python, Power BI, and a published interactive website.

🌍 **[Explore the live interactive globe →](https://claude.ai/code/artifact/cd72cb07-9ac7-413b-9323-8cc4db6ea4e1)**

---

## The finding

India grows a **calorie surplus** and has **more malnourished children than any country on
Earth**. Both are true simultaneously.

Testing 125 countries showed why:

- **Income and sanitation reduce stunting** (chronic undernutrition) — highly significant
- **Neither has any measurable effect on wasting** (acute undernutrition) — p=0.24, p=0.38
- **Food production is uncorrelated with wasting** — r = −0.028
- **What predicts wasting is the mother** — her anaemia and her baby's birthweight, both p<0.001
- **India sits +7.9 pp above its own predicted wasting** — the largest unexplained gap of any country
- **Only anaemia** separates countries beating their odds from those failing — 13 of 15 other characteristics show no significant difference

> **We keep treating hunger as a food problem. The data says it is a mothers problem —
> and we have been solving the wrong one.**

📄 **Full analysis: [docs/FINDINGS.md](docs/FINDINGS.md)**

---

## Data sources — all public, all fetched programmatically

| Source | Records | What it contributes |
|---|---|---|
| [World Bank WDI](https://data.worldbank.org) | 236,600 | 35 indicators — outcomes and drivers on one grid |
| [FAOSTAT](https://www.fao.org/faostat/en/#data/FS) | 247,132 | Dietary energy *requirement*, sex-disaggregated hunger, absolute counts |
| [Our World in Data](https://ourworldindata.org) | 62,069 | Global Hunger Index, calorie supply, UCDP conflict, EM-DAT disasters |
| [WFP food prices (HDX)](https://data.humdata.org) | 494,948 | Monthly prices by market — the only within-year data |
| [WFP HungerMap LIVE](https://hungermap.wfp.org) | 80 countries | Near-real-time food insecurity |

Nothing hand-entered, estimated, or synthetic. Full registry with licences and
provenance: **[docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)**

---

## Pipeline

```
ingest_worldbank.py ─┐
ingest_owid.py       ├─→ clean_integrate.py ─→ master_panel.csv ─┬─→ build_sql.py ──→ SQL Server
ingest_faostat.py    │   (harmonise, de-censor,  5,819 × 106     │   (star schema)   ↓
ingest_wfp.py        │    carry-forward + age)                    │              Power BI
ingest_maternal.py ──┘                                            │
                                                                  ├─→ analyze_*.py ─→ regressions,
                                                                  │                   clustering,
                                                                  │                   residuals
                                                                  ├─→ make_figures.py → 8 charts
                                                                  └─→ build_globe.py ─→ website
```

### Analysis-driven data collection

`ingest_maternal.py` exists because the Step 5 regression pointed at maternal health. Eight
more indicators were fetched **after** the first models ran, not before. Let the analysis
tell you what data you still need.

---

## Data quality — 8 issues found and handled

Documented at discovery, not swept away:

| Issue | Treatment |
|---|---|
| Calorie data back to year **1274** | Not an error — OWID splices FAO (1961+) with historical reconstructions. Panel restricted to 2000–2025 |
| Conflict deaths for **2026** | UCDP year-to-date preliminary data. Dropped — plotted raw it looks like conflict collapsed |
| FAO **left-censors** `<0.1`, `<2.5` | 3,287 values kept at upper bound + logged. Dropping them would delete every low-hunger country |
| Nutrition surveys are **3–5 yearly** | Carried forward max 6 years with an explicit `_age_yrs` column. **Nothing interpolated** |
| FAO ships **M49 codes**, not ISO3 | Crosswalked via `pycountry`; 43 unmatched written to disk |
| Aggregates mixed with countries | Split into a separate table so "World" can't enter a country ranking |
| Bangladesh price dated **1900-08-15** | Source error. Dropped |
| FAO **3-year moving averages** | Parsed to midpoint year, `year_label` retained so smoothing is never hidden |

**The `_age_yrs` column is load-bearing.** India's 18.7% wasting is a *2020* survey. Every
table, chart and dashboard shows how old each number is.

---

## Deliverables

| | What | Where |
|---|---|---|
| 🌍 | **Interactive website** — rotating globe, 165 clickable countries, 6 analytical dashboards | [live link](https://claude.ai/code/artifact/cd72cb07-9ac7-413b-9323-8cc4db6ea4e1) · `outputs/hunger_atlas.html` |
| 🗄️ | **SQL Server database** — star schema, 757,732 rows, 2 views | `sql/` |
| 📊 | **Power BI** — 40+ DAX measures, theme, setup guide | `powerbi/` |
| 📈 | **8 figures** — publication quality, validated palette | `outputs/figures/` |
| 📄 | **Findings** — full written analysis | `docs/FINDINGS.md` |
| 🔍 | **Result tables** — every query and model output | `outputs/tables/` |

### SQL techniques
CTEs · `RANK()` · `ROW_NUMBER()` · `LAG()` · `FIRST_VALUE`/`LAST_VALUE` · `NTILE(10)` ·
`AVG() OVER (PARTITION BY)` · conditional-aggregation pivots · **Pearson correlation
computed in pure SQL** — see `sql/03_analysis_queries.sql`

### Statistical methods
Multivariate OLS with standardised coefficients · VIF multicollinearity checks · residual
analysis · k-means clustering · Welch's t-test · region fixed effects · correlation chains

---

## Reproducing

```bash
pip install pandas numpy matplotlib seaborn statsmodels scikit-learn \
            openpyxl requests pycountry pyodbc sqlalchemy

cd src
python ingest_worldbank.py     # 182k rows
python ingest_owid.py          # 62k rows
python ingest_faostat.py       # 247k rows
python ingest_wfp.py           # 495k rows
python ingest_maternal.py      # +54k rows

python clean_integrate.py      # → master_panel.csv
python build_sql.py            # → SQL Server (needs MSSQL$SQLEXPRESS running)
python run_sql_analysis.py     # → 10 query result sets

python analyze_drivers.py      # regressions + clustering
python analyze_enigma.py       # residuals + region effects
python analyze_deep.py         # burden, life course, over-performers
python analyze_seasonality.py  # monthly price analysis

python make_figures.py         # → 8 PNGs
python build_globe_data.py     # → globe payload
python build_globe.py          # → hunger_atlas.html
```

Everything except `build_sql.py` and `run_sql_analysis.py` runs without SQL Server.

---

## Honest limitations

- **Correlational, not causal.** Strong association under extensive controls. Proving cause
  needs trials.
- **Cross-sectional** main models — one row per country, its most recent real survey.
- **n varies 88–162** by specification (complete-case). Each model reports its own.
- **Seasonality covers 7 countries** — enough to describe India, not enough for a
  cross-country causal test, so none is claimed.
- **One hypothesis was dropped**, not fudged: whether India's wasting is a survey-timing
  artefact couldn't be tested with available data, so it isn't in the findings.

---

*Built with Claude Code. Analysis, database, figures and website generated end-to-end;
Power BI report assembled from the supplied schema, measures and guide.*
