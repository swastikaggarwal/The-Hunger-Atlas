/* =====================================================================
   HungerAnalytics - star schema (Microsoft SQL Server 2022)
   =====================================================================
   Two fact tables at DIFFERENT grains, deliberately kept separate:

     fact_hunger       country x year x indicator   (long/EAV form)
     fact_food_prices  market  x commodity x month  (monthly, ~495k rows)

   fact_hunger is stored LONG rather than wide because:
     - 95 indicators would make an unusable 95-column table
     - Power BI can slice by indicator with a single measure
     - adding an indicator later needs no DDL change
   A wide VIEW is provided on top for regression / correlation work.
   ===================================================================== */

IF OBJECT_ID('dbo.fact_food_prices', 'U') IS NOT NULL DROP TABLE dbo.fact_food_prices;
IF OBJECT_ID('dbo.fact_hunger',      'U') IS NOT NULL DROP TABLE dbo.fact_hunger;
IF OBJECT_ID('dbo.dim_market',       'U') IS NOT NULL DROP TABLE dbo.dim_market;
IF OBJECT_ID('dbo.dim_commodity',    'U') IS NOT NULL DROP TABLE dbo.dim_commodity;
IF OBJECT_ID('dbo.dim_indicator',    'U') IS NOT NULL DROP TABLE dbo.dim_indicator;
IF OBJECT_ID('dbo.dim_year',         'U') IS NOT NULL DROP TABLE dbo.dim_year;
IF OBJECT_ID('dbo.dim_country',      'U') IS NOT NULL DROP TABLE dbo.dim_country;
GO

/* ---------------------------------------------------------------- dims */
CREATE TABLE dbo.dim_country (
    country_key   INT IDENTITY(1,1) PRIMARY KEY,
    iso3          CHAR(3)      NOT NULL UNIQUE,
    country_name  NVARCHAR(120) NOT NULL,
    region        NVARCHAR(80)  NULL,
    income_group  NVARCHAR(40)  NULL,
    latitude      FLOAT         NULL,
    longitude     FLOAT         NULL
);
GO

CREATE TABLE dbo.dim_year (
    year_key  INT PRIMARY KEY,
    decade    NVARCHAR(10) NOT NULL,
    is_sdg_era BIT NOT NULL          -- SDG 2 (Zero Hunger) baseline is 2015
);
GO

CREATE TABLE dbo.dim_indicator (
    indicator_key   INT IDENTITY(1,1) PRIMARY KEY,
    indicator_code  NVARCHAR(80)  NOT NULL UNIQUE,
    indicator_name  NVARCHAR(200) NOT NULL,
    category        NVARCHAR(60)  NOT NULL,
    unit            NVARCHAR(40)  NULL,
    source          NVARCHAR(60)  NOT NULL,
    is_survey_based BIT           NOT NULL,
    higher_is_worse BIT           NULL   -- drives conditional formatting in Power BI
);
GO

CREATE TABLE dbo.dim_commodity (
    commodity_key INT IDENTITY(1,1) PRIMARY KEY,
    commodity_id  NVARCHAR(40)  NOT NULL UNIQUE,
    commodity     NVARCHAR(160) NOT NULL,
    category      NVARCHAR(80)  NULL
);
GO

CREATE TABLE dbo.dim_market (
    market_key  INT IDENTITY(1,1) PRIMARY KEY,
    market_id   NVARCHAR(40)  NOT NULL,
    market      NVARCHAR(160) NULL,
    admin1      NVARCHAR(160) NULL,
    admin2      NVARCHAR(160) NULL,
    iso3        CHAR(3)       NOT NULL,
    latitude    FLOAT         NULL,
    longitude   FLOAT         NULL,
    CONSTRAINT uq_market UNIQUE (market_id, iso3)
);
GO

/* --------------------------------------------------------------- facts */
CREATE TABLE dbo.fact_hunger (
    country_key   INT   NOT NULL REFERENCES dbo.dim_country(country_key),
    year_key      INT   NOT NULL REFERENCES dbo.dim_year(year_key),
    indicator_key INT   NOT NULL REFERENCES dbo.dim_indicator(indicator_key),
    value         FLOAT NOT NULL,
    data_age_yrs  FLOAT NULL,      -- 0 = measured this year; >0 = carried forward
    CONSTRAINT pk_fact_hunger PRIMARY KEY (country_key, year_key, indicator_key)
);
GO

CREATE TABLE dbo.fact_food_prices (
    price_key     BIGINT IDENTITY(1,1) PRIMARY KEY,
    country_key   INT      NOT NULL REFERENCES dbo.dim_country(country_key),
    market_key    INT      NULL     REFERENCES dbo.dim_market(market_key),
    commodity_key INT      NOT NULL REFERENCES dbo.dim_commodity(commodity_key),
    price_date    DATE     NOT NULL,
    year_key      INT      NOT NULL,
    month_num     TINYINT  NOT NULL,
    price         FLOAT    NULL,
    usd_price     FLOAT    NULL,
    currency      NVARCHAR(10) NULL,
    unit          NVARCHAR(60) NULL,
    price_type    NVARCHAR(40) NULL
);
GO

/* ------------------------------------------------------------- indexes */
CREATE INDEX ix_fact_hunger_ind_year ON dbo.fact_hunger (indicator_key, year_key) INCLUDE (value);
CREATE INDEX ix_fact_hunger_country  ON dbo.fact_hunger (country_key)            INCLUDE (value);
CREATE INDEX ix_prices_country_date  ON dbo.fact_food_prices (country_key, price_date) INCLUDE (usd_price);
CREATE INDEX ix_prices_commodity     ON dbo.fact_food_prices (commodity_key, year_key, month_num);
GO
