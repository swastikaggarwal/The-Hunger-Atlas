# Power BI setup — ~15 minutes

The database is already built and loaded. Power BI Desktop is the one tool that
needs a human at the keyboard (there's no scriptable path to place visuals on a
canvas), so this is the click-by-click.

**What already exists:** `HungerAnalytics` on `localhost\SQLEXPRESS`, 7 tables,
2 views, 757,732 rows. Nothing to install.

---

## 1 · Connect (2 min)

1. Open **Power BI Desktop**
2. **Home → Get Data → SQL Server**
3. Fill in:
   - **Server:** `localhost\SQLEXPRESS`
   - **Database:** `HungerAnalytics`
   - **Data Connectivity mode:** **Import** ← important, not DirectQuery
4. Click **OK**
5. Authentication: **Windows** → *Use my current credentials* → **Connect**
6. If a certificate warning appears, click **OK** (it's a local server)

## 2 · Choose tables (1 min)

Tick exactly these:

```
☑ dim_country      ☑ fact_hunger
☑ dim_year         ☑ fact_food_prices
☑ dim_indicator    ☑ vw_hunger_wide      ← the pivoted view, for scatter charts
☑ dim_commodity
☑ dim_market
```

Click **Load**. The 495k price rows take about a minute.

## 3 · Check the relationships (3 min)

**Model view** (left sidebar, third icon). Power BI usually auto-detects these.
Verify each is **one-to-many**, single direction, arrow pointing *from* dim *to* fact:

| From (one) | To (many) |
|---|---|
| `dim_country[country_key]` | `fact_hunger[country_key]` |
| `dim_year[year_key]` | `fact_hunger[year_key]` |
| `dim_indicator[indicator_key]` | `fact_hunger[indicator_key]` |
| `dim_country[country_key]` | `fact_food_prices[country_key]` |
| `dim_commodity[commodity_key]` | `fact_food_prices[commodity_key]` |
| `dim_market[market_key]` | `fact_food_prices[market_key]` |

⚠️ **Leave `vw_hunger_wide` unrelated.** It's a standalone flat table for scatter
plots. Relating it would create ambiguous paths.

If a relationship is missing, drag the key from the dim onto the fact.

## 4 · Add the measures (5 min)

1. **Home → Enter Data**, name the table `_Measures`, leave one blank column, **Load**
2. Right-click `_Measures` → **New measure**
3. Paste each block from **`DAX_MEASURES.txt`**, one at a time

Start with these eight — they power every visual below:

```
Wasting %              Wasted Children (M)     Data Age (yrs)
Stunting %             Undernourished (M)      Freshness Label
Women Anaemic %        Wasting Rank
```

Then hide the dummy column: right-click it → **Hide in report view**.

> **Note on time intelligence:** `dim_year` is a plain integer table, not a Power BI
> date table, so `DATEADD` / `SAMEPERIODLASTYEAR` will not work against it. The file
> uses the explicit year-offset pattern (`Wasting % Prev Year`) instead. If you later
> want real date functions, add a proper Date table and mark it as such.

## 5 · Format the model (2 min)

Select each measure and set its format in the **Measure tools** ribbon:

| Measure | Format | Decimals |
|---|---|---|
| `Wasting %`, `Stunting %`, `Women Anaemic %` | Decimal number | 1 |
| `Wasted Children (M)`, `Undernourished (M)` | Decimal number | 1 |
| `GDP per capita` | Whole number, thousands separator | 0 |
| `Share of Global Wasted Children` | Percentage | 1 |

Also: select `dim_country[latitude]` → **Data category: Latitude**, and
`longitude` → **Longitude**. Maps won't work otherwise.

---

## 6 · Build the four pages

### Page 1 — "Global Overview"

| Visual | Fields |
|---|---|
| **Card** | `Undernourished (M)` — title it *"People undernourished worldwide"* |
| **Card** | `Wasted Children (M)` |
| **Line chart** | Axis `dim_year[year_key]`, Values `Undernourished (M)` |
| **Filled map** | Location `dim_country[iso3]`, Colour `Wasting %` |
| **Slicer** | `dim_year[year_key]` |
| **Slicer** | `dim_country[region]` |

On the map: **Format → Fill colours → fx** → Gradient, min `#cde2fb` → max `#0d366b`.
That's the validated sequential blue ramp — do not use a rainbow scale.

### Page 2 — "The Paradox"

| Visual | Fields |
|---|---|
| **Scatter** | X `vw_hunger_wide[surplus_kcal]`, Y `vw_hunger_wide[wasting_pct]`, Details `country_name`, Size `population` |
| **Bar chart** | Axis `country_name`, Values `Wasted Children (M)`, Top-10 filter |
| **Table** | `country_name`, `Wasting %`, `Freshness Label`, `Wasting Rank`, `Headcount Rank`, `Rank Divergence` |

The scatter is the money visual: countries in the **top-right quadrant have a
calorie surplus AND high child wasting**. Add a constant line at x=0.

### Page 3 — "India Deep Dive"

Filter the whole page to India: **Filters pane → dim_country[iso3] is IND**.

| Visual | Fields |
|---|---|
| **Multi-row card** | `Wasting %`, `Stunting %`, `Women Anaemic %`, `Low Birthweight %` |
| **Card** | `Freshness Label` — ⚠️ *always show this; India's wasting is a 2020 survey* |
| **Line chart** | Axis `year_key`, Values `Wasting %` and `Stunting %` |
| **Bar chart** | Axis `dim_indicator[indicator_name]`, Values `Selected Indicator Value`, filtered to the maternal-health category |

### Page 4 — "Seasonality"

| Visual | Fields |
|---|---|
| **Line chart** | Axis `fact_food_prices[month_num]`, Values `Seasonal Deviation %`, Legend `dim_commodity[category]` |
| **Slicer** | `dim_country[country_name]` |
| **Slicer** | `dim_commodity[commodity]` |
| **Bar chart** | Axis `commodity`, Values `Seasonal Swing (pp)`, Top-12 |

---

## 7 · Theme (1 min)

**View → Themes → Browse for themes** → select `hunger_theme.json` (in this folder).
It applies the validated palette so the report matches the Python figures.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "Cannot connect to server" | Check the service is running: `Get-Service MSSQL$SQLEXPRESS`. If stopped: `Start-Service MSSQL$SQLEXPRESS` |
| Login timeout | SQL Express sleeps when idle. Retry once — it wakes up |
| Map shows nothing | `latitude`/`longitude` need **Data category** set (step 5) |
| Measure returns blank | The indicator has no data for that country-year. Check `Freshness Label` |
| Numbers look wrong | Confirm you're **not** filtering `vw_hunger_wide` and `fact_hunger` together — they're unrelated by design |
