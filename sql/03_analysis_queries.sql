/* =====================================================================
   HungerAnalytics - analysis queries
   =====================================================================
   Each query answers one stated business question.
   Techniques used: CTEs, window functions (RANK, LAG, NTILE, AVG OVER),
   self-joins, conditional aggregation, correlation by hand.
   ===================================================================== */


/* ---------------------------------------------------------------------
   Q1. How many people are undernourished worldwide, and is the world on
       track for SDG 2 (Zero Hunger by 2030)?
   Technique: aggregation + LAG for year-on-year delta.
   --------------------------------------------------------------------- */
WITH world_total AS (
    SELECT
        [year],
        SUM(undernourished_people) / 1e6 AS undernourished_millions,
        SUM(population)            / 1e6 AS population_millions
    FROM dbo.vw_hunger_wide
    WHERE undernourished_people IS NOT NULL
    GROUP BY [year]
)
SELECT
    [year],
    CAST(undernourished_millions AS DECIMAL(10,1))                       AS undernourished_millions,
    CAST(undernourished_millions * 100.0
         / NULLIF(population_millions, 0) AS DECIMAL(5,2))               AS pct_of_covered_pop,
    CAST(undernourished_millions
         - LAG(undernourished_millions) OVER (ORDER BY [year])
         AS DECIMAL(10,1))                                               AS yoy_change_millions
FROM world_total
ORDER BY [year];


/* ---------------------------------------------------------------------
   Q2. Which countries are worst on the Global Hunger Index, and does the
       GHI band agree with the raw undernourishment ranking?
   Technique: RANK() over two different measures, then compare.
   --------------------------------------------------------------------- */
WITH latest_ghi AS (
    SELECT iso3, country_name, region, ghi_score, undernourishment_pct, wasting_pct, [year],
           ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE ghi_score IS NOT NULL
),
ranked AS (
    SELECT
        country_name, region, [year], ghi_score, undernourishment_pct, wasting_pct,
        RANK() OVER (ORDER BY ghi_score           DESC) AS rank_by_ghi,
        RANK() OVER (ORDER BY undernourishment_pct DESC) AS rank_by_undernourishment
    FROM latest_ghi
    WHERE rn = 1
)
SELECT TOP 30
    rank_by_ghi,
    country_name,
    region,
    [year],
    ghi_score,
    undernourishment_pct,
    wasting_pct,
    rank_by_undernourishment,
    rank_by_undernourishment - rank_by_ghi AS rank_disagreement   -- large = the two measures disagree
FROM ranked
ORDER BY rank_by_ghi;


/* ---------------------------------------------------------------------
   Q3. Who improved most and who went backwards, 2001 -> latest?
   Technique: FIRST_VALUE / LAST_VALUE window functions.
   --------------------------------------------------------------------- */
WITH series AS (
    SELECT iso3, country_name, region, [year], undernourishment_pct,
           FIRST_VALUE(undernourishment_pct) OVER (
               PARTITION BY iso3 ORDER BY [year]
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)  AS first_val,
           LAST_VALUE(undernourishment_pct) OVER (
               PARTITION BY iso3 ORDER BY [year]
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)  AS last_val,
           FIRST_VALUE([year]) OVER (
               PARTITION BY iso3 ORDER BY [year]
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)  AS first_year,
           LAST_VALUE([year]) OVER (
               PARTITION BY iso3 ORDER BY [year]
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING)  AS last_year
    FROM dbo.vw_hunger_wide
    WHERE undernourishment_pct IS NOT NULL
),
change AS (
    SELECT DISTINCT country_name, region, first_year, last_year, first_val, last_val,
           last_val - first_val AS change_pp
    FROM series
    WHERE last_year - first_year >= 15      -- only judge countries with a long series
)
SELECT TOP 15 'MOST IMPROVED' AS bucket, country_name, region,
       first_year, first_val, last_year, last_val, change_pp
FROM change ORDER BY change_pp ASC;
-- swap to  ORDER BY change_pp DESC  for the countries that went backwards


/* ---------------------------------------------------------------------
   Q4. THE CENTRAL QUESTION - is hunger a production problem?
       Find countries with MORE calories than they need but high child wasting.
   Technique: CTE + filtering on a derived measure.
   --------------------------------------------------------------------- */
WITH latest AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE wasting_pct IS NOT NULL AND surplus_kcal IS NOT NULL AND region IS NOT NULL
)
SELECT
    country_name,
    region,
    [year],
    CAST(surplus_kcal AS INT)                       AS calorie_surplus_per_day,
    wasting_pct,
    stunting_pct,
    CAST(gdp_per_capita AS INT)                     AS gdp_per_capita_ppp,
    consumption_inequality_cv,
    CASE WHEN surplus_kcal > 0 AND wasting_pct > 8
         THEN 'PARADOX: enough food, hungry children'
         ELSE 'consistent' END                      AS diagnosis
FROM latest
WHERE rn = 1 AND surplus_kcal > 0 AND wasting_pct > 8
ORDER BY wasting_pct DESC;


/* ---------------------------------------------------------------------
   Q5. Does money explain child wasting? Bucket countries into GDP deciles
       and compare average wasting.
   Technique: NTILE() window function.
   --------------------------------------------------------------------- */
WITH latest AS (
    SELECT iso3, country_name, gdp_per_capita, wasting_pct, stunting_pct,
           ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE wasting_pct IS NOT NULL AND gdp_per_capita IS NOT NULL
),
deciles AS (
    SELECT *, NTILE(10) OVER (ORDER BY gdp_per_capita) AS gdp_decile
    FROM latest WHERE rn = 1
)
SELECT
    gdp_decile,
    COUNT(*)                                        AS n_countries,
    CAST(AVG(gdp_per_capita) AS INT)                AS avg_gdp_ppp,
    CAST(AVG(wasting_pct)  AS DECIMAL(5,2))         AS avg_wasting_pct,
    CAST(AVG(stunting_pct) AS DECIMAL(5,2))         AS avg_stunting_pct,
    CAST(MAX(wasting_pct)  AS DECIMAL(5,2))         AS worst_wasting_in_decile
FROM deciles
GROUP BY gdp_decile
ORDER BY gdp_decile;


/* ---------------------------------------------------------------------
   Q6. India benchmarked against structural peers.
   Technique: self-contained peer list + RANK.
   --------------------------------------------------------------------- */
WITH latest AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE wasting_pct IS NOT NULL
)
SELECT
    country_name,
    [year],
    wasting_pct,
    wasting_data_age_yrs                            AS survey_age_yrs,
    stunting_pct,
    anemia_children_pct,
    CAST(gdp_per_capita AS INT)                     AS gdp_ppp,
    CAST(surplus_kcal   AS INT)                     AS calorie_surplus,
    RANK() OVER (ORDER BY wasting_pct DESC)         AS wasting_rank_in_peer_group
FROM latest
WHERE rn = 1
  AND iso3 IN ('IND','CHN','BGD','PAK','NPL','LKA','BRA','NGA','ETH','VNM','IDN','PHL')
ORDER BY wasting_pct DESC;


/* ---------------------------------------------------------------------
   Q7. Gender gap - where are women most disadvantaged?
   --------------------------------------------------------------------- */
WITH latest AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE gender_gap_pp IS NOT NULL
)
SELECT TOP 20
    country_name, region, [year],
    CAST(gender_gap_pp AS DECIMAL(5,2)) AS women_minus_men_pp,
    CAST(female_literacy_pct AS DECIMAL(5,1)) AS female_literacy_pct
FROM latest WHERE rn = 1
ORDER BY gender_gap_pp DESC;


/* ---------------------------------------------------------------------
   Q8. SEASONALITY - which months are most expensive for staple food?
       Answers "which seasons hit hardest".
   Technique: rebased index (in the view) + monthly aggregation.
   --------------------------------------------------------------------- */
SELECT
    country_name,
    month_num,
    COUNT(*)                                        AS observations,
    CAST(AVG(price_index) AS DECIMAL(6,2))          AS avg_price_index,
    CAST(AVG(price_index) - 100 AS DECIMAL(6,2))    AS pct_above_own_average
FROM dbo.vw_price_seasonality
WHERE commodity_category IN ('cereals and tubers', 'pulses and nuts')
  AND [year] >= 2010
GROUP BY country_name, month_num
ORDER BY country_name, month_num;


/* ---------------------------------------------------------------------
   Q9. Data freshness audit - how much of the panel is carried-forward
       survey data rather than a fresh measurement?
   --------------------------------------------------------------------- */
SELECT
    i.indicator_code,
    i.category,
    COUNT(*)                                                        AS total_rows,
    SUM(CASE WHEN f.data_age_yrs = 0 THEN 1 ELSE 0 END)             AS measured_rows,
    SUM(CASE WHEN f.data_age_yrs > 0 THEN 1 ELSE 0 END)             AS carried_forward_rows,
    CAST(AVG(f.data_age_yrs) AS DECIMAL(4,2))                       AS avg_age_yrs,
    MAX(f.data_age_yrs)                                             AS max_age_yrs
FROM dbo.fact_hunger f
JOIN dbo.dim_indicator i ON i.indicator_key = f.indicator_key
WHERE f.data_age_yrs IS NOT NULL
GROUP BY i.indicator_code, i.category
ORDER BY avg_age_yrs DESC;


/* ---------------------------------------------------------------------
   Q10. Correlation of each driver with child wasting, computed in pure SQL.
        Pearson r = (n*Sxy - Sx*Sy) / sqrt((n*Sxx - Sx^2)*(n*Syy - Sy^2))
   Technique: manual correlation via aggregation - no stats library needed.
   --------------------------------------------------------------------- */
WITH latest AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY iso3 ORDER BY [year] DESC) AS rn
    FROM dbo.vw_hunger_wide
    WHERE wasting_pct IS NOT NULL
),
base AS (SELECT * FROM latest WHERE rn = 1),
pairs AS (
    SELECT 'gdp_per_capita'      AS driver, gdp_per_capita      AS x, wasting_pct AS y FROM base
    UNION ALL SELECT 'poverty_pct',          poverty_pct,           wasting_pct FROM base
    UNION ALL SELECT 'female_literacy_pct',  female_literacy_pct,   wasting_pct FROM base
    UNION ALL SELECT 'sanitation_pct',       sanitation_pct,        wasting_pct FROM base
    UNION ALL SELECT 'low_birthweight_pct',  low_birthweight_pct,   wasting_pct FROM base
    UNION ALL SELECT 'surplus_kcal',         surplus_kcal,          wasting_pct FROM base
    UNION ALL SELECT 'cereal_share_pct',     cereal_share_pct,      wasting_pct FROM base
    UNION ALL SELECT 'animal_protein_share', animal_protein_share_pct, wasting_pct FROM base
    UNION ALL SELECT 'consumption_ineq_cv',  consumption_inequality_cv, wasting_pct FROM base
    UNION ALL SELECT 'gini',                 gini,                  wasting_pct FROM base
    UNION ALL SELECT 'conflict_per_100k',    conflict_deaths_per_100k, wasting_pct FROM base
    UNION ALL SELECT 'food_production_idx',  food_production_index, wasting_pct FROM base
)
SELECT
    driver,
    COUNT(*) AS n,
    CAST(
      (COUNT(*) * SUM(x*y) - SUM(x) * SUM(y))
      / NULLIF(SQRT( (COUNT(*)*SUM(x*x) - SUM(x)*SUM(x))
                   * (COUNT(*)*SUM(y*y) - SUM(y)*SUM(y)) ), 0)
      AS DECIMAL(5,3))                              AS pearson_r_with_wasting
FROM pairs
WHERE x IS NOT NULL AND y IS NOT NULL
GROUP BY driver
HAVING COUNT(*) >= 30
ORDER BY ABS(
    (COUNT(*) * SUM(x*y) - SUM(x) * SUM(y))
    / NULLIF(SQRT( (COUNT(*)*SUM(x*x) - SUM(x)*SUM(x))
                 * (COUNT(*)*SUM(y*y) - SUM(y)*SUM(y)) ), 0)) DESC;
