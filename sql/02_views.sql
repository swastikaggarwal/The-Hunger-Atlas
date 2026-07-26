/* =====================================================================
   Analytical views
   =====================================================================
   fact_hunger is stored long (good for Power BI slicing, bad for stats).
   vw_hunger_wide pivots the key indicators back to one row per country-year
   so correlation / regression / scatter work is a simple SELECT.
   ===================================================================== */

IF OBJECT_ID('dbo.vw_hunger_wide', 'V') IS NOT NULL DROP VIEW dbo.vw_hunger_wide;
GO

CREATE VIEW dbo.vw_hunger_wide AS
SELECT
    c.iso3,
    c.country_name,
    c.region,
    c.income_group,
    f.year_key AS [year],
    /* hunger outcomes */
    MAX(CASE WHEN i.indicator_code = 'undernourishment_pct'          THEN f.value END) AS undernourishment_pct,
    MAX(CASE WHEN i.indicator_code = 'food_insecure_mod_sev_pct'     THEN f.value END) AS food_insecure_pct,
    MAX(CASE WHEN i.indicator_code = 'ghi_score'                     THEN f.value END) AS ghi_score,
    /* child nutrition */
    MAX(CASE WHEN i.indicator_code = 'stunting_u5_pct'               THEN f.value END) AS stunting_pct,
    MAX(CASE WHEN i.indicator_code = 'wasting_u5_pct'                THEN f.value END) AS wasting_pct,
    MAX(CASE WHEN i.indicator_code = 'under5_mortality_per_1000'     THEN f.value END) AS u5_mortality,
    MAX(CASE WHEN i.indicator_code = 'low_birthweight_pct'           THEN f.value END) AS low_birthweight_pct,
    MAX(CASE WHEN i.indicator_code = 'anemia_children_pct'           THEN f.value END) AS anemia_children_pct,
    MAX(CASE WHEN i.indicator_code = 'exclusive_breastfeeding_pct'   THEN f.value END) AS breastfeeding_pct,
    /* food supply + the derived surplus */
    MAX(CASE WHEN i.indicator_code = 'des_kcal'                      THEN f.value END) AS supply_kcal,
    MAX(CASE WHEN i.indicator_code = 'avg_energy_req_kcal'           THEN f.value END) AS requirement_kcal,
    MAX(CASE WHEN i.indicator_code = 'calorie_surplus_kcal'          THEN f.value END) AS surplus_kcal,
    MAX(CASE WHEN i.indicator_code = 'food_production_index'         THEN f.value END) AS food_production_index,
    /* diet quality + distribution */
    MAX(CASE WHEN i.indicator_code = 'animal_protein_share_pct'      THEN f.value END) AS animal_protein_share_pct,
    MAX(CASE WHEN i.indicator_code = 'cereal_share_of_energy_pct'    THEN f.value END) AS cereal_share_pct,
    MAX(CASE WHEN i.indicator_code = 'caloric_consumption_cv'        THEN f.value END) AS consumption_inequality_cv,
    MAX(CASE WHEN i.indicator_code = 'cost_healthy_diet_ppp_per_day' THEN f.value END) AS cost_healthy_diet,
    /* economic + social */
    MAX(CASE WHEN i.indicator_code = 'gdp_per_capita_ppp'            THEN f.value END) AS gdp_per_capita,
    MAX(CASE WHEN i.indicator_code = 'poverty_215_pct'               THEN f.value END) AS poverty_pct,
    MAX(CASE WHEN i.indicator_code = 'gini_index'                    THEN f.value END) AS gini,
    MAX(CASE WHEN i.indicator_code = 'female_literacy_pct'           THEN f.value END) AS female_literacy_pct,
    MAX(CASE WHEN i.indicator_code = 'basic_sanitation_pct'          THEN f.value END) AS sanitation_pct,
    MAX(CASE WHEN i.indicator_code = 'rural_population_pct'          THEN f.value END) AS rural_pct,
    /* gender + shocks + scale */
    MAX(CASE WHEN i.indicator_code = 'fi_gender_gap_pp'              THEN f.value END) AS gender_gap_pp,
    MAX(CASE WHEN i.indicator_code = 'conflict_deaths_per_100k'      THEN f.value END) AS conflict_deaths_per_100k,
    MAX(CASE WHEN i.indicator_code = 'obesity_adult_pct'             THEN f.value END) AS obesity_pct,
    MAX(CASE WHEN i.indicator_code = 'population_total'              THEN f.value END) AS population,
    MAX(CASE WHEN i.indicator_code = 'undernourished_people_calc'    THEN f.value END) AS undernourished_people,
    /* freshness: how stale is the wasting survey behind this row? */
    MAX(CASE WHEN i.indicator_code = 'wasting_u5_pct'                THEN f.data_age_yrs END) AS wasting_data_age_yrs
FROM dbo.fact_hunger    f
JOIN dbo.dim_country    c ON c.country_key   = f.country_key
JOIN dbo.dim_indicator  i ON i.indicator_key = f.indicator_key
GROUP BY c.iso3, c.country_name, c.region, c.income_group, f.year_key;
GO

/* ---------------------------------------------------------------------
   Monthly food price index, rebased per commodity-market to its own
   long-run mean. Rebasing is what makes markets comparable at all.
   --------------------------------------------------------------------- */
IF OBJECT_ID('dbo.vw_price_seasonality', 'V') IS NOT NULL DROP VIEW dbo.vw_price_seasonality;
GO

CREATE VIEW dbo.vw_price_seasonality AS
SELECT
    c.iso3,
    c.country_name,
    cm.commodity,
    cm.category          AS commodity_category,
    p.year_key           AS [year],
    p.month_num,
    p.usd_price,
    AVG(p.usd_price) OVER (PARTITION BY p.commodity_key, p.market_key) AS mean_usd_price,
    p.usd_price
      / NULLIF(AVG(p.usd_price) OVER (PARTITION BY p.commodity_key, p.market_key), 0)
      * 100.0                                                          AS price_index
FROM dbo.fact_food_prices p
JOIN dbo.dim_country      c  ON c.country_key   = p.country_key
JOIN dbo.dim_commodity    cm ON cm.commodity_key = p.commodity_key
WHERE p.usd_price IS NOT NULL AND p.usd_price > 0;
GO
