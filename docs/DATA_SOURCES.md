# Data Sources

Every figure in this project traces back to one of the sources below. All are
public, free, and were downloaded programmatically (see `src/ingest_*.py`) so
the whole pipeline is reproducible from scratch.

**Nothing here is hand-typed, estimated, or synthetic.**

---

## 1. World Bank — World Development Indicators

| | |
|---|---|
| **Endpoint** | `https://api.worldbank.org/v2/country/all/indicator/{code}` |
| **Portal** | https://data.worldbank.org |
| **Licence** | CC BY 4.0 |
| **Auth** | None |
| **Script** | `src/ingest_worldbank.py` |
| **Volume** | 182,520 rows · 27 indicators · 260 entities · 2000–2025 |

The harmonised republication of FAO / UNICEF / WHO / UN-DESA statistics. Used as
the project's **spine** because it puts hunger outcomes and their economic drivers
on one identical `iso3 × year` grid.

Indicator groups: undernourishment & food insecurity · child stunting/wasting/underweight ·
under-5 mortality · anaemia · population & demography · GDP, poverty, Gini, inflation ·
food production · water, sanitation, female literacy, health spend.

---

## 2. Our World in Data (grapher exports)

| | |
|---|---|
| **Endpoint** | `https://ourworldindata.org/grapher/{slug}.csv?csvType=full` |
| **Licence** | CC BY 4.0 |
| **Auth** | None |
| **Script** | `src/ingest_owid.py` |
| **Volume** | 62,069 rows · 14 indicators · 228 countries |

OWID is a **republisher**. Primary attribution is recorded in
`data/raw/owid/PROVENANCE.csv` and must be used when citing:

| Series | Primary source |
|---|---|
| Global Hunger Index | Welthungerhilfe & Concern Worldwide |
| Number undernourished / prevalence | FAO — SOFI, SDG 2.1.1 |
| Cost of a healthy diet | FAO / World Bank — CoAHD |
| Calorie / protein / fat supply | FAO — Food Balance Sheets |
| Deaths in armed conflicts | UCDP — Georeferenced Event Dataset |
| Deaths from natural disasters | EM-DAT, CRED / UCLouvain |
| Severe food insecurity (FIES) | FAO — Food Insecurity Experience Scale |

---

## 3. FAOSTAT — Suite of Food Security Indicators

| | |
|---|---|
| **Endpoint** | `https://bulks-faostat.fao.org/production/Food_Security_Data_E_All_Data_(Normalized).zip` |
| **Portal** | https://www.fao.org/faostat/en/#data/FS |
| **Licence** | CC BY 4.0 |
| **Auth** | None |
| **Script** | `src/ingest_faostat.py` |
| **Volume** | 247,132 rows · 68 indicators · 246 areas · 2000–2025 |

Taken **direct from the primary source** rather than a republisher, because FAO
exposes indicators nobody else does:

- Average dietary energy supply **adequacy** (supply vs requirement)
- Minimum & average dietary energy **requirement** — lets us compute a true deficit
- Cereal **import dependency** ratio
- **Sex-disaggregated** food insecurity counts (male vs female adults) ⭐
- Per-capita food supply **variability** (a volatility/vulnerability measure)
- Caloric **losses at retail** level (the distribution-waste angle)
- Absolute counts in millions (stunted, wasted, anaemic women, low birthweight)

⚠️ Many FAO series are published as **3-year moving averages** (`"2020-2022"`).
The ingest parses these to a midpoint year but preserves `year_label`, so the
smoothing is never hidden.

---

## 4. WFP HungerMap LIVE

| | |
|---|---|
| **Endpoint** | `https://api.hungermapdata.org/v1/foodsecurity/country` |
| **Portal** | https://hungermap.wfp.org |
| **Auth** | None |
| **Script** | `src/ingest_wfp.py` |
| **Volume** | 80 countries, current snapshot |

Near-real-time estimate of people with insufficient food consumption. Answers
*"how many people are hungry right now"*.

⚠️ Carries a `dataType` flag — **PREDICTION 48 · SURVEY 30 · MIXED 2**. Modelled
values must be visually distinguished from measured ones in any dashboard.

Metrics: `fcs` (food consumption score), `rcsi` (reduced coping strategy index),
health access, market access, livelihood coping — each as both people-count and prevalence.

---

## 5. WFP Food Prices (via HDX)

| | |
|---|---|
| **Endpoint** | `https://data.humdata.org/dataset/wfp-food-prices-for-{country}` (resolved via CKAN API) |
| **Licence** | CC BY-IGO |
| **Auth** | None |
| **Script** | `src/ingest_wfp.py` |
| **Volume** | 494,949 rows · 7 countries · monthly · 1994–2026 |

| Country | Rows | Coverage |
|---|---|---|
| India | 207,521 | 1994-01 → 2026-05 |
| Nigeria | 87,963 | 2002-01 → 2026-05 |
| Yemen | 59,913 | 2009-03 → 2026-06 |
| Ethiopia | 54,757 | 2000-01 → 2026-05 |
| Afghanistan | 43,278 | 2000-01 → 2026-07 |
| Bangladesh | 28,322 | 1900-08 → 2026-05 ⚠️ |
| Pakistan | 13,195 | 2004-01 → 2026-05 |

The **only within-year granular source** in the project — retail price per
commodity per market per month. This powers the seasonality analysis.

---

## Data quality issues found during ingest

Logged here at discovery; handled in `src/clean_integrate.py`.

| # | Issue | Source | Diagnosis | Treatment |
|---|---|---|---|---|
| 1 | Calorie supply years back to **1274** | OWID `food-supply-kcal` | **Not an error.** OWID splices FAO Food Balance Sheets (1961+) with historical reconstructions by economic historians for a few European countries + USA. Different measurement regime. | Restrict panel to 2000–2025; flag pre-1961 as separate methodology, never trend-mix. |
| 2 | Conflict deaths for **2026** | OWID / UCDP | **Not an error.** UCDP publishes preliminary year-to-date candidate data. Today is 2026-07-26, so 2026 is ~7 months complete. | Exclude or explicitly flag as partial — otherwise it falsely looks like conflict collapsed. |
| 3 | Bangladesh food price dated **1900-08-15** | WFP / HDX | Data entry error in the source. | Drop rows before first plausible date per country. |
| 4 | FAO 3-year moving averages | FAOSTAT | Intentional smoothing by FAO. | Midpoint year + retain `year_label`. |
| 5 | HungerMap `PREDICTION` vs `SURVEY` | WFP | 48 of 80 countries are modelled, not measured. | Keep flag; distinguish in all visuals. |
| 6 | Aggregates mixed with countries | World Bank, OWID | `WLD`, `SAS`, `OWID_*` etc. sit alongside real countries and would double-count. | Separated into their own table; project aggregates recomputed by us so the maths is auditable. |
| 7 | Sparse survey indicators | World Bank | Stunting has only 851 non-null of 6,890 — surveys (DHS/MICS) run every 3–5 years, not annually. | Do **not** interpolate blindly; use last-observation-carried-forward with an explicit age-of-data column. |

---

## Reproducing

```bash
pip install pandas matplotlib seaborn statsmodels scikit-learn openpyxl requests
cd src
python ingest_worldbank.py
python ingest_owid.py
python ingest_faostat.py
python ingest_wfp.py
```
