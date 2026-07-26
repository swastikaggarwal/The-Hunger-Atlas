/* ===========================================================================
   knowledge.js — offline keyword responder for The Hunger Atlas
   ---------------------------------------------------------------------------
   Same architecture as the portfolio: chat.js tries /api/chat (Groq) first and
   falls back to this file, so the page still answers questions when opened as a
   plain file with no backend at all.

   Every figure here is copied from knowledge/hunger-atlas.md, which is the
   single source of truth. Nothing is invented.
   =========================================================================== */
(function () {
  "use strict";

  const S = (s) => s.replace(/\s+/g, " ").trim();

  /* ---------------------------------------------------------------- chunks */
  const CHUNKS = [
    {
      id: "project",
      w: 1,
      keys: ["what is this", "what's this", "about the project", "about this project",
        "whole project", "what does this project", "overview", "summary of the project",
        "explain the project", "what did you build", "what is the hunger atlas",
        "tell me about this", "purpose", "goal of this", "project all about",
        "describe the project", "summarise", "summarize", "problem does this project",
        "explain this project", "this project about", "the project about"],
      title: "What this project is",
      html: `<p>An end-to-end data analytics project built around one question:
        <b>if a country grows more food than its people need, why are its children still starving?</b></p>
      <p>It analyses <b>987,000 records</b> from <b>five public sources</b> across
        <b>165 countries</b>, 2000–2025.</p>
      <p>The conclusion contradicts how most hunger policy is funded:
        <b>child wasting is not caused by a shortage of food.</b> It is driven by the
        nutritional state of mothers, and it is inherited across generations.
        We have been solving the wrong problem.</p>`,
      chips: ["Show me the main finding", "What data sources?", "What techniques did you use?"],
    },
    {
      id: "finding-main",
      w: 1,
      keys: ["main finding", "biggest finding", "key finding", "headline finding",
        "most important finding", "what did you find", "what's the finding", "conclusion",
        "so what", "punchline", "takeaway", "your findings", "analysis conclude",
        "did the analysis", "insights did you", "what insights"],
      title: "The main finding",
      html: `<p>Stunting and wasting are <b>different diseases with different causes</b>,
        and almost everyone treats them as one thing.</p>
      <ul>
        <li><b>Stunting</b> (too short for age, chronic) responds strongly to income
          and sanitation — both p&lt;0.01.</li>
        <li><b>Wasting</b> (too thin for height, acute) responds to <b>neither</b> —
          GDP p=0.24, sanitation p=0.38. Statistically invisible.</li>
      </ul>
      <p>What predicts wasting is the mother: <b>anaemia in pregnancy (+1.687, p&lt;0.001)</b>
        and <b>low birthweight (+1.668, p&lt;0.001)</b>. With those in the model, GDP's
        coefficient is +0.123 at <b>p=0.80</b> — not weak, nothing.</p>`,
      chips: ["Why doesn't food production help?", "What about India?", "Is this causal?"],
    },
    {
      id: "food-production",
      w: 1.2,
      keys: ["food production", "produce more food", "growing more food", "production irrelevant",
        "why doesn't food", "why does not food", "grow more", "agricultural output",
        "surplus", "paradox", "enough food", "producing more food", "more food not",
        "not the answer", "food production matter"],
      title: "Food production is statistically irrelevant",
      html: `<p>Correlation of the FAO food production index with child wasting:
        <b>r = −0.028</b>. Effectively zero.</p>
      <p>Added to the regression it scores <b>p = 0.384 (not significant)</b>, and
        adjusted R² <i>falls</i> from 0.458 to 0.445 — <b>the model gets worse</b>.</p>
      <p>India makes it concrete: calorie supply 2,663 kcal/day against a requirement of
        2,336 — a <b>surplus of +327</b> that grew <b>8× between 2015 and 2023</b>.
        Undernourishment is only 12%. Child wasting is <b>18.7%</b>, the highest in the world.</p>
      <p><b>20 countries</b> have a calorie surplus <i>and</i> wasting above 8%.</p>`,
      chips: ["Then what does cause it?", "Show me the seasonality evidence"],
    },
    {
      id: "maternal",
      w: 1,
      keys: ["mother", "maternal", "anaemia", "anemia", "birthweight", "birth weight",
        "pregnancy", "pregnant", "women", "what causes wasting", "real cause", "root cause",
        "causes child wasting", "real drivers", "real driver", "children get wasted",
        "why do children", "actually causes"],
      title: "The cause is maternal nutrition",
      html: `<p>Adding maternal indicators lifts the wasting model from R² 0.475 to
        <b>0.590</b>, and income drops out entirely.</p>
      <table><thead><tr><th>Predictor</th><th>Coef</th><th>p</th></tr></thead><tbody>
        <tr><td>Anaemia in pregnancy</td><td>+1.687</td><td>&lt;0.001</td></tr>
        <tr><td>Low birthweight</td><td>+1.668</td><td>&lt;0.001</td></tr>
        <tr><td>Female secondary enrolment</td><td>−0.232</td><td>0.564</td></tr>
        <tr><td><b>GDP per capita</b></td><td><b>+0.123</b></td><td><b>0.800</b></td></tr>
      </tbody></table>
      <p>The mirror image holds for stunting: GDP significant (p=0.028), maternal anaemia
        not (p=0.811). <b>A clean dissociation.</b></p>`,
      chips: ["Show the intergenerational chain", "What separates the winners?"],
    },
    {
      id: "chain",
      w: 1,
      keys: ["intergenerational", "inherited", "chain", "generation", "loop", "cycle",
        "passed down", "life course", "life stage", "at what age", "which age",
        "child marriage", "adolescent pregnancy", "teenage pregnancy", "married before",
        "between generations", "pass between"],
      title: "Hunger is inherited — every link holds",
      html: `<p>All correlations below are significant at p&lt;0.001:</p>
      <pre>teen pregnancy   → maternal anaemia    r = +0.637
child marriage   → low birthweight     r = +0.512
maternal anaemia → low birthweight     r = +0.517
low birthweight  → child wasting       r = +0.622
low birthweight  → child stunting      r = +0.598
child anaemia    → child wasting       r = +0.551
women anaemic    → children anaemic    r = +0.817  ← strongest</pre>
      <p>An undernourished girl becomes an undernourished mother, delivers a small baby,
        and that baby becomes a wasted child. <b>Hunger here is not an annual event.</b></p>
      <p>India's own life course is worse than the world median at <b>8 of 10 stages</b> —
        but notably <i>better</i> on teenage pregnancy (14.4 vs 46.8 per 1,000) and
        breastfeeding (63.7% vs 42.8%). The failure is women's own nutrition:
        <b>52.6% anaemic</b> vs a 25.7% median, and <b>27.4% of babies underweight</b>
        vs 10.6%.</p>`,
      chips: ["Why is India the worst case?", "What should be done?"],
    },
    {
      id: "india",
      w: 1,
      keys: ["india", "indian", "why india", "india worst", "about india"],
      title: "India — the world's largest unexplained case",
      html: `<p>Predicting India's wasting from its own income, sanitation, birthweight and
        rural share gives <b>10.8%</b>. Actual is <b>18.7%</b>.</p>
      <p>That <b>+7.9 pp gap is rank #1 of 125 countries</b> — the largest unexplained
        excess in the world.</p>
      <p>South Asia as a region carries a <b>+2.88 pp penalty vs Sub-Saharan Africa</b>
        (p=0.010) even after those controls. The nutrition literature calls this the
        <b>"Asian Enigma"</b>; this analysis reproduces it independently.</p>
      <p>Meanwhile <b>Rwanda</b> records 1.1% actual against 4.6% predicted — a poorer
        country comfortably beating its own odds. So do Malawi, Lesotho and Mozambique.</p>
      <p>Scale: <b>22.2 million wasted children — 38.3% of the world's total</b>, 5.7× the
        next country. Plus 37.4M stunted and <b>203.5M anaemic women</b> (7.2× Pakistan).</p>
      <p><i>Caveat: 18.7% is from the 2020 survey — the newest measurement that exists,
        not a 2025 reading.</i></p>`,
      chips: ["Why is Bangladesh doing better?", "What should India do?"],
    },
    {
      id: "winners",
      w: 1,
      keys: ["winners", "over-performer", "overperformer", "beat their odds", "rwanda",
        "bangladesh", "who does well", "success", "what separates", "difference between countries"],
      title: "Only anaemia separates winners from losers",
      html: `<p>Comparing the best quartile of over-performers against the worst quartile
        across <b>fifteen</b> characteristics, only two came out significant:</p>
      <table><thead><tr><th></th><th>Over</th><th>Under</th><th>p</th></tr></thead><tbody>
        <tr><td><b>Women anaemic</b></td><td>22.2%</td><td>32.3%</td><td><b>0.0003</b></td></tr>
        <tr><td><b>Anaemia in pregnancy</b></td><td>28.0%</td><td>36.5%</td><td><b>0.0024</b></td></tr>
        <tr><td>Female literacy</td><td>85.0%</td><td>75.0%</td><td>0.081 ns</td></tr>
        <tr><td>Poverty rate</td><td>18.3%</td><td>21.0%</td><td>0.703 ns</td></tr>
        <tr><td>Child marriage</td><td>21.9%</td><td>20.9%</td><td>0.796 ns</td></tr>
        <tr><td>Animal protein share</td><td>43.8%</td><td>43.9%</td><td>0.992 ns</td></tr>
      </tbody></table>
      <p><b>Thirteen of fifteen show no significant difference.</b> Not poverty, not
        literacy, not diet composition, not child marriage. Only anaemia.</p>`,
      chips: ["Show me the recommendations", "How was this tested?"],
    },
    {
      id: "ghi",
      w: 1,
      keys: ["global hunger index", "ghi", "index wrong", "is the index", "hunger index",
        "welthungerhilfe", "ranking correct", "index correct"],
      title: "The Global Hunger Index omits its best predictor",
      html: `<p>The GHI has four components: undernourishment, child stunting, child wasting,
        child mortality. <b>Anaemia is not one of them.</b></p>
      <table><thead><tr><th>Model</th><th>R²</th><th>adj R²</th></tr></thead><tbody>
        <tr><td>Baseline</td><td>0.475</td><td>0.458</td></tr>
        <tr><td>+ child anaemia</td><td>0.528</td><td>0.507 (p=0.0002)</td></tr>
        <tr><td><b>+ women's anaemia</b></td><td><b>0.552</b></td><td>0.534 (p&lt;0.0001)</td></tr>
      </tbody></table>
      <p>Adding women's anaemia explains an extra <b>7.7% of variance</b> in child wasting.
        The world's flagship hunger index is discarding real signal.</p>
      <p>Separately, GHI ranks by <b>rate</b>, which hides scale: India ranks #2 by rate
        but #1 by headcount with 38% of all wasted children.</p>`,
      chips: ["What are the recommendations?", "What are the limitations?"],
    },
    {
      id: "seasonality",
      w: 1,
      keys: ["season", "seasonal", "month", "monthly", "price", "prices", "lean season",
        "vegetables", "cereals", "which season", "when is it worst", "pds", "procurement",
        "most expensive", "food expensive", "expensive month", "cereals protected"],
      title: "Calories are protected. Nutrition is not.",
      html: `<p>From 495,000 monthly WFP price records, each series rebased to its own
        long-run average so different markets are comparable:</p>
      <table><thead><tr><th>Group</th><th>Seasonal swing</th></tr></thead><tbody>
        <tr><td>Cereals &amp; tubers</td><td>~4 pp — almost flat</td></tr>
        <tr><td>Pulses &amp; nuts</td><td>~5 pp</td></tr>
        <tr><td><b>Vegetables &amp; fruit</b></td><td><b>56 pp</b> (−28% Apr → +28% Nov)</td></tr>
        <tr><td>Tomatoes</td><td>91 pp</td></tr>
        <tr><td>Onions</td><td>61 pp</td></tr>
      </tbody></table>
      <p>India's PDS and procurement hold <b>cereals</b> steady and leave <b>vegetables</b>
        to the market. In the lean season a poor family can still afford rice and
        <b>cannot afford vegetables</b>. They get calories; they don't get micronutrients.</p>
      <p>Worst month is <b>November (+10.0%)</b>, cheapest <b>April (−5.4%)</b>.</p>
      <p>This matters because it's <b>independent confirmation</b> — a monthly price series
        and a cross-country regression, completely different data, same conclusion.</p>`,
      chips: ["What's the main finding again?", "Which countries have price data?"],
    },
    {
      id: "reversal",
      w: 1,
      keys: ["reversed", "2017", "getting worse", "trend", "world hunger trend", "sdg",
        "zero hunger", "going backwards", "how many hungry", "how many people are undernourished",
        "how many undernourished", "global trend", "world hunger"],
      title: "World hunger reversed in 2017",
      html: `<pre>2001    800 M
2017    593 M   ← low point
2019    625 M
2021    707 M
2023    693 M</pre>
      <p>Sixteen years of progress, then <b>+100 million people since 2017</b>.
        SDG 2 (Zero Hunger by 2030) hasn't merely stalled — the trend reversed.</p>`,
      chips: ["What caused the reversal?", "Show me the scale in India"],
    },
    {
      id: "clusters",
      w: 1,
      keys: ["cluster", "types of hunger", "kinds of hunger", "typology", "typologies", "k-means",
        "kmeans", "categories", "groups of countries", "clustering find", "clustering",
        "segment countries", "how did you segment"],
      title: "Four distinct types of hunger",
      html: `<p>K-means on 128 countries across 8 standardised features found four regimes:</p>
      <table><thead><tr><th>Type</th><th>n</th><th>Signature</th></tr></thead><tbody>
        <tr><td>Post-transition</td><td>76</td><td>Low hunger, <b>26% adult obesity</b></td></tr>
        <tr><td>Chronic poverty</td><td>25</td><td>Stunting 31.5%, sanitation 29%</td></tr>
        <tr><td>Conflict collapse</td><td>2</td><td><b>Undernourishment 50.7%</b> (Somalia, CAR)</td></tr>
        <tr><td><b>Enough food, wrong food</b></td><td>25</td><td>Undernourishment 11.3% but wasting 8.5%</td></tr>
      </tbody></table>
      <p><b>India is in the fourth cluster</b> with Bangladesh, Indonesia, Nigeria and
        Cambodia — not the poverty cluster, not the conflict cluster. And within it India
        is the extreme case: 18.7% wasting against a cluster mean of 8.5%.</p>`,
      chips: ["What's in each cluster?", "What techniques did you use?"],
    },
    {
      id: "sources",
      w: 1.2,
      keys: ["data source", "sources", "where did the data", "which data", "dataset",
        "datasets", "where from", "api", "apis", "world bank", "faostat", "fao", "owid",
        "our world in data", "wfp", "hdx", "how much data", "how many records"],
      title: "Five data sources, all public",
      html: `<table><thead><tr><th>Source</th><th>Records</th><th>Contributes</th></tr></thead><tbody>
        <tr><td><b>World Bank WDI</b></td><td>236,600</td><td>35 indicators — outcomes and drivers on one grid</td></tr>
        <tr><td><b>FAOSTAT</b> (direct)</td><td>247,132</td><td>Dietary energy <i>requirement</i>, sex-disaggregated hunger, headcounts</td></tr>
        <tr><td><b>Our World in Data</b></td><td>62,069</td><td>GHI, calorie supply, UCDP conflict, EM-DAT disasters</td></tr>
        <tr><td><b>WFP prices (HDX)</b></td><td>494,948</td><td>Monthly prices by market — only within-year source</td></tr>
        <tr><td><b>WFP HungerMap</b></td><td>80 countries</td><td>Near-real-time food insecurity</td></tr>
      </tbody></table>
      <p>All keyless public APIs, fetched programmatically. <b>Nothing hand-entered,
        estimated or synthetic.</b> Licences are CC BY 4.0 except WFP prices (CC BY-IGO).</p>
      <p>FAOSTAT was taken <b>direct rather than via a republisher</b> because it exposes
        things nobody else does — dietary energy <i>requirement</i> (which lets us compute a
        true deficit instead of just supply), and sex-disaggregated food insecurity.</p>`,
      chips: ["What steps did you follow?", "What data quality problems did you hit?"],
    },
    {
      id: "methods",
      w: 1.2,
      keys: ["technique", "techniques", "method", "methods", "methodology", "how did you analyse",
        "how did you analyze", "statistics", "statistical", "regression", "model", "models",
        "ols", "what skills", "what tools", "stack", "what sql", "sql", "python",
        "did you use python", "coefficient"],
      title: "Techniques used",
      html: `<p><b>Statistical</b></p><ul>
        <li>Multivariate OLS with <b>standardised coefficients</b> so effects on different
          scales compare directly</li>
        <li><b>VIF</b> multicollinearity checks — all under 5 (log GDP 3.57, sanitation 2.71)</li>
        <li><b>Residual analysis</b> — ranking countries by actual-minus-predicted</li>
        <li><b>Region fixed effects</b> to test the South Asia penalty</li>
        <li><b>K-means</b> (k=4, 8 features) for hunger typologies</li>
        <li><b>Welch's t-test</b> for unequal-variance group comparisons</li>
        <li><b>NTILE decile analysis</b> to test whether income explains outcomes</li>
      </ul>
      <p><b>SQL (SQL Server 2022)</b> — star schema with 5 dimensions and 2 fact tables at
        different grains, 757,732 rows. CTEs, <code>RANK()</code>, <code>LAG()</code>,
        <code>NTILE(10)</code>, <code>FIRST_VALUE</code>, window functions, conditional-aggregation
        pivots, and <b>Pearson correlation computed in pure SQL</b> with no stats library.</p>
      <p><b>Tools</b> — Python (pandas, numpy, statsmodels, scikit-learn, matplotlib),
        SQL Server + T-SQL, Power BI (40+ DAX measures), JavaScript (Canvas globe and
        hand-built SVG charts, no chart library), Git.</p>`,
      chips: ["Show me the SQL", "What steps did you follow?", "What are the limitations?"],
    },
    {
      id: "steps",
      w: 1.2,
      keys: ["steps", "step by step", "process", "workflow", "pipeline", "how did you build",
        "how was this built", "stages", "what did you do first", "order", "what sequence",
        "in what order", "walk me through"],
      title: "The seven steps",
      html: `<ol>
        <li><b>Define the problem</b> — turn "hunger" into a testable contradiction:
          surplus food alongside starving children.</li>
        <li><b>Gather data</b> — five sources, one ingest script each, raw files saved
          before any transformation as an audit trail.</li>
        <li><b>Clean errors</b> — harmonise country identity, handle censored values,
          split aggregates from countries. Eight distinct issues found and documented.</li>
        <li><b>Integrate</b> — one panel keyed on <code>iso3 × year</code>, 5,819 rows ×
          106 columns, plus derived metrics that exist in no source.</li>
        <li><b>Analyse</b> — SQL for ranking and windowing, Python for regression,
          clustering and hypothesis tests.</li>
        <li><b>Visualise</b> — 8 figures, this interactive globe with 7 dashboards, and a
          Power BI model.</li>
        <li><b>Interpret</b> — six recommendations plus stated limitations.</li>
      </ol>
      <p>One detail worth noting: <b>data collection was revisited mid-analysis.</b> When
        the first regressions pointed at maternal health, eight more maternal indicators were
        fetched — <i>after</i> the models, not speculatively up front.</p>`,
      chips: ["What data quality problems did you hit?", "What techniques did you use?"],
    },
    {
      id: "quality",
      w: 1,
      keys: ["data quality", "cleaning", "clean the data", "errors", "problems", "issues",
        "missing data", "messy", "censored", "carry forward", "interpolate", "bugs",
        "outliers", "handle outliers", "quality problems", "errors in the data"],
      title: "Eight data quality issues, all documented",
      html: `<ol>
        <li><b>Calorie data back to year 1274</b> — not an error; OWID splices FAO (1961+)
          with historical reconstructions. Panel restricted to 2000–2025.</li>
        <li><b>Conflict deaths for 2026</b> — UCDP preliminary year-to-date. Plotted raw it
          looks like world conflict collapsed. Dropped.</li>
        <li><b>FAO left-censors small values</b> as <code>&lt;0.1</code>, <code>&lt;2.5</code>
          — 3,287 values. Dropping them would delete every low-hunger country. Kept at their
          upper bound and logged.</li>
        <li><b>Nutrition surveys run every 3–5 years.</b> Stunting had 851 non-null of 6,890
          rows. Carried forward max 6 years with an explicit age flag on every value —
          <b>nothing interpolated</b>.</li>
        <li><b>FAO ships UN M49 codes, not ISO3</b> — crosswalked via pycountry; 43 unmatched
          written to disk rather than silently dropped.</li>
        <li><b>Aggregates mixed with countries</b> — "World" and "South Asia" would
          double-count in rankings. Split into a separate table.</li>
        <li><b>Bangladesh price dated 1900-08-15</b> — source data-entry error. Dropped.</li>
        <li><b>FAO 3-year moving averages</b> — parsed to a midpoint year with the original
          label retained, so smoothing is never hidden.</li>
      </ol>
      <p>The data-age flag is load-bearing: India's 18.7% is a <b>2020</b> survey, and every
        chart on this page shows how old each number is.</p>`,
      chips: ["What are the limitations?", "What steps did you follow?"],
    },
    {
      id: "limits",
      w: 1.2,
      keys: ["limitation", "limitations", "caveat", "caveats", "weakness", "is this causal",
        "causal", "causation", "prove", "proof", "criticism", "flaw", "assumption", "assumptions",
        "reliable and public", "is the data reliable"],
      title: "Limitations — stated plainly",
      html: `<ul>
        <li><b>Correlational, not causal.</b> Strong association under extensive controls,
          but proving cause needs trials, not a panel.</li>
        <li><b>Cross-sectional</b> main models — one row per country, its most recent real
          survey — so cohort and period effects can't be separated.</li>
        <li><b>n varies 88–162</b> by specification because of complete-case analysis.
          Each model reports its own n.</li>
        <li><b>Survey cadence.</b> India's 18.7% is from 2020 — the newest measurement that
          exists, not a current reading.</li>
        <li><b>Seasonality covers 7 countries</b> — enough to describe India, not enough for
          a cross-country causal test, so none is claimed.</li>
        <li><b>One hypothesis was abandoned rather than fudged.</b> Whether India's wasting is
          inflated by survey timing couldn't be tested — fieldwork dates aren't available for
          125 countries, and DHS/MICS surveys deliberately span seasons. It's omitted.</li>
      </ul>`,
      chips: ["What's the main finding?", "How was it tested?"],
    },
    {
      id: "recommend",
      w: 1,
      keys: ["recommend", "recommendation", "what should be done", "solution", "solutions",
        "fix", "policy", "action", "what to do", "intervention", "advice"],
      title: "Six recommendations",
      html: `<ol>
        <li><b>Stop treating hunger as a production problem.</b> Food supply is uncorrelated
          with child wasting — agricultural output is the wrong lever.</li>
        <li><b>Target women before pregnancy, not children after birth.</b> The chain starts
          at maternal anaemia; intervening at the child is intervening late.</li>
        <li><b>Separate stunting policy from wasting policy.</b> Income and sanitation for
          one; maternal nutrition for the other.</li>
        <li><b>Extend price stabilisation beyond cereals.</b> Protecting calories while
          leaving micronutrients to seasonal markets produces exactly India's outcome.</li>
        <li><b>Add anaemia to hunger indices.</b> It carries independent signal the
          four-component GHI discards.</li>
        <li><b>Report headcounts alongside rates.</b> A 38% share of the global burden is
          invisible in a rate ranking.</li>
      </ol>`,
      chips: ["What's the evidence for #2?", "What are the limitations?"],
    },
    {
      id: "scale",
      w: 1,
      keys: ["how many children", "millions", "headcount", "absolute", "most in total",
        "highest total", "biggest total",
        "scale", "22.2", "biggest burden", "most children"],
      title: "Scale — rates hide where the children are",
      html: `<table><thead><tr><th></th><th>India</th><th>Next highest</th></tr></thead><tbody>
        <tr><td>Wasted children</td><td><b>22.2 M — 38.3% of world</b></td><td>Nigeria 3.9 M</td></tr>
        <tr><td>Stunted children</td><td><b>37.4 M</b></td><td>Nigeria 11.4 M</td></tr>
        <tr><td>Anaemic women</td><td><b>203.5 M</b></td><td>Pakistan 28.2 M (7.2×)</td></tr>
        <tr><td>Undernourished</td><td>142.5 M</td><td>Nigeria 51.6 M</td></tr>
      </tbody></table>
      <p>By <b>rate</b> India ranks #2 (South Sudan is higher — with 0.4M children).
        By <b>headcount</b> India is #1 with 5.7× the runner-up.</p>
      <p><b>More than one in three of the world's wasted children is Indian</b>, and a
        rate-based ranking makes that invisible.</p>`,
      chips: ["Why is India the worst case?", "Is the Global Hunger Index wrong?"],
    },
    {
      id: "layman",
      w: 1,
      keys: ["simple", "simply", "layman", "explain like", "eli5", "plain english",
        "i don't understand", "dont understand", "beginner", "no background", "not technical", "non technical", "plain english",
        "for a beginner", "like im five", "like i am five"],
      title: "In plain English",
      html: `<p>Everyone assumes hunger means there isn't enough food. Grow more food, feed
        more people.</p>
      <p><b>India grows more food than its people need to eat</b> — a real surplus, and it's
        been growing. India also has <b>more malnourished children than any country on Earth</b>.
        Both are true at once.</p>
      <p>There are two kinds of hungry child, and people mix them up. A <b>stunted</b> child is
        too short for their age — years of accumulated damage. A <b>wasted</b> child is too thin
        for their height — sharp, recent, dangerous now.</p>
      <p>Getting richer and building toilets fixes stunting. It does <b>nothing</b> for wasting.
        India's economy grew <b>79%</b> in fourteen years: stunting fell 26%, wasting fell 7%.</p>
      <p>So what causes it? <b>The mother.</b> 27% of Indian babies are born underweight
        (world median 10.6%) because 52.6% of Indian women are anaemic. A small baby becomes a
        wasted child; a wasted girl becomes an undernourished mother.</p>
      <p>One line: <b>we keep treating hunger as a food problem, and the data says it's a
        mothers problem.</b></p>`,
      chips: ["Show me the numbers", "What should be done?"],
    },
    {
      id: "how-to-use",
      w: 1,
      keys: ["how do i use", "how to use", "navigate", "what can i do here", "controls",
        "help", "instructions", "click", "dropdown", "how does the dropdown",
        "how does the globe", "what are the controls"],
      title: "How to use this page",
      html: `<ul>
        <li><b>Click any country</b> on the globe — it stops spinning, zooms in, and every
          chart on the page rebuilds around it.</li>
        <li><b>Drag</b> to spin, <b>scroll</b> to zoom, <b>Reset view</b> to go back.</li>
        <li><b>Recolour the globe</b> with the metric dropdown — 9 indicators.</li>
        <li><b>Search</b> a country by name; the box clears itself so you can search again.</li>
        <li>Cards badged <b>selected</b> follow your country. Cards badged <b>global</b> are
          whole-analysis results and deliberately stay fixed.</li>
        <li><b>Ask anything</b> in this box — including "tell me about Kenya", which switches
          the whole page to Kenya.</li>
      </ul>`,
      chips: ["Tell me about Kenya", "What is this project about?"],
    },
  ];

  /* ------------------------------------------------------- glossary lookup */
  const TERMS = {
    "pp": "<b>pp = percentage points.</b> The plain gap between two percentages. Going from 10% to 15% is a rise of 5 pp — not 5%, and not 50%.",
    "percentage point": "<b>pp = percentage points.</b> The plain gap between two percentages. 10% to 15% is a rise of 5 pp.",
    "kcal": "<b>kcal/day</b> = kilocalories per person per day, i.e. everyday calories. A typical adult needs about 2,300.",
    "ppp": "<b>PPP $</b> = dollars adjusted for local cost of living, so $1 buys the same amount everywhere. It makes rich and poor countries fairly comparable.",
    "r squared": "<b>R²</b> is the share of variation in the outcome the model explains. R² = 0.475 means the model accounts for 47.5% of the differences between countries.",
    "r2": "<b>R²</b> is the share of variation the model explains. 0.475 = 47.5%.",
    "p value": "<b>p-value</b> = the chance a result is coincidence. p&lt;0.05 means under a 1-in-20 chance of being a fluke, so it's treated as real. <b>ns</b> means not significant.",
    "r": "<b>r</b> is the correlation coefficient — it runs from &minus;1 to +1 and measures how tightly two things move together. <b>0 means no relationship.</b> The food-production figure in this project is &minus;0.028 — essentially nothing.",
    "correlation": "<b>r</b> (correlation) runs from −1 to +1 and measures how tightly two things move together. <b>0 means no relationship.</b> The food-production figure here is −0.028 — essentially nothing.",
    "wasting": "<b>Wasting</b> = a child too thin for their height. Acute and recent; a wasted child is in immediate danger. Measured as weight-for-height below −2 SD.",
    "stunting": "<b>Stunting</b> = a child too short for their age. Chronic damage built up over years, largely irreversible after age two. Measured as height-for-age below −2 SD.",
    "anaemia": "<b>Anaemia</b> = too little haemoglobin in the blood, usually from iron deficiency. Causes exhaustion, and in pregnancy it produces small babies.",
    "anemia": "<b>Anaemia</b> = too little haemoglobin in the blood, usually iron deficiency. In pregnancy it produces small babies.",
    "low birthweight": "<b>Low birthweight</b> = a baby born under 2.5 kg. It starts life already behind, and it is the strongest single predictor of child wasting in this analysis.",
    "undernourishment": "<b>Undernourishment</b> = not getting enough calories for daily energy needs. Note it counts <i>calories only</i> — someone can eat enough and still be badly nourished.",
    "residual": "<b>Residual</b> = actual minus predicted. If a country's wasting is 18.7% and the model predicts 10.8%, the residual is +7.9 pp — the part the drivers don't explain.",
    "median": "<b>World median</b> = the middle country when all are ranked, so half sit above and half below. More honest than an average, which a few extreme countries can drag around.",
    "standardised coefficient": "A <b>standardised coefficient</b> is the effect on the outcome per one standard deviation of the driver. It lets you compare predictors measured on totally different scales.",
    "vif": "<b>VIF</b> (variance inflation factor) detects predictors that overlap too much. Above 5 is a problem; all four core predictors here are under 4.",
    "rebased": "<b>Rebased to 100</b> means each price series is compared to its own long-run average, so markets in different countries and currencies can be read on one scale. +28% means 28% dearer than that item's normal price.",
  };

  /* --------------------------------------------------------------- matcher */

  /* Single significant words that route to a chunk. Phrase matching alone was
     far too brittle — "what is the project all about" matched nothing because
     no key happened to be phrased that way. Word-level scoring means any
     sentence containing a topic word lands somewhere sensible. */
  const WORDS = {
    project: ["project", "atlas", "study", "research", "thesis", "dissertation"],
    "finding-main": ["finding", "findings", "result", "results", "conclusion", "conclusions",
      "discovered", "insight", "insights", "takeaway", "punchline"],
    "food-production": ["production", "produce", "producing", "grow", "growing", "grew",
      "surplus", "paradox", "harvest", "crops", "yield", "farming", "agriculture",
      "agricultural", "output"],
    maternal: ["mother", "mothers", "maternal", "anaemia", "anemia", "anaemic", "anemic",
      "birthweight", "pregnancy", "pregnant", "iron", "cause", "causes", "causing", "driver",
      "drivers"],
    chain: ["intergenerational", "inherited", "inherit", "inherits", "chain", "generation",
      "generations", "loop", "cycle", "lifecourse", "adolescent", "teenage", "marriage"],
    india: ["india", "indian", "bharat"],
    winners: ["winner", "winners", "overperformer", "overperformers", "rwanda", "bangladesh",
      "malawi", "lesotho", "mozambique", "succeed", "succeeded", "beat", "beating",
      "separates", "outperform", "outperforms"],
    ghi: ["ghi", "welthungerhilfe", "ranking", "rankings"],
    seasonality: ["season", "seasons", "seasonal", "seasonality", "month", "months",
      "monthly", "price", "prices", "lean", "vegetable", "vegetables", "cereal", "cereals",
      "pds", "procurement", "tomato", "tomatoes", "onion", "onions", "market", "markets"],
    reversal: ["reversed", "reverse", "reversal", "worsening", "trend", "trends", "sdg",
      "backwards", "stalled", "2017", "undernourished", "hungry"],
    clusters: ["cluster", "clusters", "clustering", "typology", "typologies", "kmeans",
      "segment", "segments", "categorise", "categorize"],
    sources: ["source", "sources", "dataset", "datasets", "api", "apis", "fao", "faostat",
      "worldbank", "owid", "wfp", "hdx", "records", "provenance", "licence", "license"],
    methods: ["technique", "techniques", "method", "methods", "methodology", "statistics",
      "statistical", "regression", "regressions", "ols", "vif", "sql", "python", "pandas",
      "tool", "tools", "skill", "skills", "stack", "coefficient", "coefficients",
      "significance", "significant"],
    steps: ["step", "steps", "process", "workflow", "pipeline", "sequence", "phases"],
    quality: ["cleaning", "cleaned", "error", "errors", "messy", "censored", "wrangling",
      "preprocessing", "duplicates", "outlier", "outliers", "validation"],
    limits: ["limitation", "limitations", "caveat", "caveats", "weakness", "weaknesses",
      "causal", "causation", "causality", "proof", "prove", "reliable", "trustworthy",
      "criticism", "flaw", "flaws", "assumption", "assumptions"],
    recommend: ["recommend", "recommends", "recommendation", "recommendations", "solution",
      "solutions", "policy", "policies", "intervention", "interventions", "advice",
      "actionable"],
    scale: ["million", "millions", "headcount", "headcounts", "absolute", "burden",
      "worldwide", "globally"],
    layman: ["simple", "simply", "simpler", "layman", "eli5", "plain", "beginner",
      "nontechnical", "grandmother"],
    "how-to-use": ["navigate", "controls", "instructions", "clicking", "dropdown",
      "buttons", "interact"],
  };

  // invert once: token -> [chunkId, ...]
  const WORD_INDEX = {};
  for (const id in WORDS) {
    for (const w of WORDS[id]) (WORD_INDEX[w] ||= []).push(id);
  }

  // words that carry no topical signal
  const STOP = new Set(("a an and are as at be been but by can could did do does for from " +
    "get give had has have how i if in into is it its me more most my of on or our out " +
    "over so some tell than that the their them then there these they this those to us " +
    "was we were what when where which who whom whose why will with would you your " +
    "about all also am any been being between both each here just like now only other " +
    "please show see much lot").split(" "));

  function normalise(q) {
    return " " + S(String(q || "").toLowerCase().replace(/[^\w\s%]/g, " ")) + " ";
  }

  function scoreChunk(chunk, nq, tokens) {
    let score = 0;

    // 1. phrase hits — strongest signal, weighted by phrase length
    for (const k of chunk.keys) {
      const kk = k.toLowerCase();
      const n = k.split(" ").length;
      if (nq.includes(" " + kk + " ")) score += 12 * n;
      else if (nq.includes(" " + kk + "s ") || nq.includes(" " + kk + "es ")) score += 10 * n;
      else if (nq.includes(" " + kk)) score += 7 * n;
      else if (kk.length > 5 && nq.includes(kk)) score += 3;
    }

    // 2. word hits — the safety net that makes unanticipated phrasing work
    const own = WORDS[chunk.id] || [];
    for (const t of tokens) {
      if (own.includes(t)) score += 6;
    }

    return score * (chunk.w || 1);
  }

  function tokenise(nq) {
    return nq.split(" ").filter(t => t.length > 1 && !STOP.has(t));
  }

  /* Greetings, thanks, and "who are you" — handled before topic matching so a
     one-word hello never falls through to the "I don't have that one" reply. */
  const GREET = /^\s*(hi|hii+|hey+|hello+|yo|hiya|howdy|hola|namaste|namaskar|sup|good\s*(morning|afternoon|evening|day)|greetings)\b[\s!.?]*$/i;
  const THANKS = /^\s*(thanks|thank\s*you|thanx|thx|ty|cheers|nice|cool|great|awesome|amazing|good\s*job|well\s*done|perfect|ok|okay|got\s*it)\b[\s!.?]*$/i;
  const BYE = /^\s*(bye|goodbye|see\s*you|cya|later)\b[\s!.?]*$/i;
  const WHOAREYOU = /\b(who\s+are\s+you|what\s+are\s+you|are\s+you\s+(an?\s+)?(ai|bot|robot|human|chatgpt)|what\s+can\s+you\s+do|how\s+do\s+you\s+work|are\s+you\s+real)\b/i;

  function smallTalk(nq) {
    const raw = nq.trim();
    const chips = ["What is this project about?", "What did you find?",
      "Explain it simply", "Tell me about India"];

    if (GREET.test(raw)) return {
      title: null,
      html: `<p>Hello. I'm the guide to <b>The Hunger Atlas</b> — a study of why countries
        that grow enough food still have starving children.</p>
      <p>Ask me anything about it: the finding, the methods, the five data sources, the
        limitations, or any of the <b>165 countries</b> (naming one switches the whole page
        to it). I answer from the project's own data and won't invent numbers.</p>`,
      chips, source: "knowledge",
    };

    if (THANKS.test(raw)) return {
      title: null,
      html: `<p>Any time. There's a lot more in here — the seven steps, the SQL, the eight
        data-quality problems, or any country you name.</p>`,
      chips, source: "knowledge",
    };

    if (BYE.test(raw)) return {
      title: null,
      html: `<p>Thanks for looking. The globe keeps spinning if you want to come back.</p>`,
      chips, source: "knowledge",
    };

    if (WHOAREYOU.test(raw)) return {
      title: null,
      html: `<p>I'm the built-in guide to this project. Everything I say comes from the
        project's knowledge base and the live page data — I don't make numbers up, and if I
        don't know something I'll say so.</p>
      <p>I can cover the question we asked, the eight findings, all five data sources, the
        techniques, every data-quality issue, the limitations, and all 165 countries.</p>`,
      chips, source: "knowledge",
    };

    return null;
  }

  function findTerm(nq) {
    let best = null, bestLen = 0;
    for (const t in TERMS) {
      if (nq.includes(" " + t + " ") || nq.includes(" " + t + "s ")) {
        if (t.length > bestLen) { best = t; bestLen = t.length; }
      }
    }
    return best;
  }

  /* ------------------------------------------------------ country matching */

  /* Nobody types "Russian Federation" or "Iran, Islamic Rep." — they type
     "Russia" and "Iran". Matching only the official World Bank names meant
     dozens of countries were unreachable. */
  const MANUAL_ALIASES = {
    russia: "Russian Federation", "russian federation": "Russian Federation",
    iran: "Iran, Islamic Rep.", persia: "Iran, Islamic Rep.",
    vietnam: "Viet Nam", "viet nam": "Viet Nam",
    laos: "Lao PDR", "lao pdr": "Lao PDR",
    egypt: "Egypt, Arab Rep.",
    syria: "Syrian Arab Republic",
    yemen: "Yemen, Rep.",
    venezuela: "Venezuela, RB",
    turkey: "Turkiye", turkiye: "Turkiye",
    "czech republic": "Czechia", czechia: "Czechia",
    slovakia: "Slovak Republic",
    kyrgyzstan: "Kyrgyz Republic",
    brunei: "Brunei Darussalam",
    "cape verde": "Cabo Verde",
    "east timor": "Timor-Leste",
    swaziland: "Eswatini",
    macedonia: "North Macedonia",
    burma: "Myanmar",
    "ivory coast": "Cote d'Ivoire",
    usa: "United States", "u s a": "United States", america: "United States",
    "united states of america": "United States",
    uk: "United Kingdom", britain: "United Kingdom", england: "United Kingdom",
    "great britain": "United Kingdom",
    uae: "United Arab Emirates", emirates: "United Arab Emirates",
    korea: "Korea, Rep.", "south korea": "Korea, Rep.",
    "north korea": "Korea, Dem. People's Rep.", dprk: "Korea, Dem. People's Rep.",
    congo: "Congo, Dem. Rep.", drc: "Congo, Dem. Rep.", "dr congo": "Congo, Dem. Rep.",
    "democratic republic of congo": "Congo, Dem. Rep.",
    "republic of congo": "Congo, Rep.",
    car: "Central African Republic",
    somalia: "Somalia, Fed. Rep.", somaliland: "Somalia, Fed. Rep.",
    gambia: "Gambia, The", bahamas: "Bahamas, The",
    micronesia: "Micronesia, Fed. Sts.",
    "st lucia": "St. Lucia", "saint lucia": "St. Lucia",
    "hong kong": "Hong Kong SAR, China",
    "bosnia": "Bosnia and Herzegovina",
    "cabo verde": "Cabo Verde",
    "netherlands": "Netherlands", holland: "Netherlands",
    bharat: "India", hindustan: "India",
  };

  let ALIAS_INDEX = null, ALIAS_FOR = null;

  /** alias -> official name, built once from whatever list the page supplies */
  function buildAliases(names) {
    if (ALIAS_FOR === names) return ALIAS_INDEX;
    const idx = {};
    const clean = s => s.toLowerCase().replace(/[^\w\s]/g, " ").replace(/\s+/g, " ").trim();

    // the official name itself
    for (const name of names) idx[clean(name)] = name;

    // everything before the first comma, e.g. "Yemen, Rep." -> "yemen".
    // Skip it when two countries would claim the same short form ("Congo").
    const shortCounts = {};
    for (const name of names) {
      const short = clean(name.split(",")[0]);
      if (short && short !== clean(name)) shortCounts[short] = (shortCounts[short] || 0) + 1;
    }
    for (const name of names) {
      const short = clean(name.split(",")[0]);
      if (short && shortCounts[short] === 1 && !idx[short]) idx[short] = name;
    }

    // hand-written aliases win, but only if that country is actually present
    const present = new Set(names);
    for (const a in MANUAL_ALIASES) {
      const target = MANUAL_ALIASES[a];
      if (present.has(target)) idx[clean(a)] = target;
    }

    ALIAS_INDEX = idx; ALIAS_FOR = names;
    return idx;
  }

  /* Every country mentioned, in the order they appear, longest-match first so
     "South Sudan" beats "Sudan" and "Central African Republic" beats "Africa".
     Returns [{name, at}] sorted by position in the sentence. */
  function findCountries(nq, names) {
    const idx = buildAliases(names);
    const found = [];
    const claimed = [];          // character spans already taken

    const aliases = Object.keys(idx).sort((a, b) => b.length - a.length);
    for (const alias of aliases) {
      // 2 chars is the floor so "uk" works. No 2-letter alias may be a common
      // English word — "us" is deliberately absent for that reason.
      if (alias.length < 2) continue;
      for (const pat of [" " + alias + " ", " " + alias + "s "]) {
        let at = nq.indexOf(pat);
        while (at !== -1) {
          const end = at + pat.length;
          const overlaps = claimed.some(([s, e]) => at < e && s < end);
          if (!overlaps && !found.some(f => f.name === idx[alias])) {
            found.push({ name: idx[alias], at });
            claimed.push([at, end]);
          }
          at = nq.indexOf(pat, at + 1);
        }
      }
    }
    return found.sort((a, b) => a.at - b.at).map(f => f.name);
  }

  function findCountry(nq, names) {
    const all = findCountries(nq, names);
    return all.length ? all[0] : null;
  }

  /* Is this phrased as a comparison? Two countries alone isn't enough —
     "India and Kenya both..." is a statement, "India vs Kenya" is a request. */
  const COMPARE_RE = /\b(compare|compares|comparing|comparison|versus|vs|v\/s|against|better than|worse than|difference between|differences between|who is better|which is better|how does .* compare|side by side|stack up)\b/i;
  function isComparison(nq, countryCount) {
    return countryCount >= 2 && (COMPARE_RE.test(nq) || countryCount >= 2);
  }

  /* ------------------------------------------------------------- public API */
  const API = {
    chunks: CHUNKS,
    terms: TERMS,

    /** Resolve free text to an official country name, honouring aliases.
        Shared with the globe's search box so "Russia" works in both places. */
    resolveCountry(text, names) {
      if (!text || !names || !names.length) return null;
      return findCountry(normalise(text), names);
    },

    /** ctx = { countryNames:[...], countryAnswer(name)->{title,html,chips} } */
    answer(question, ctx) {
      ctx = ctx || {};
      const nq = normalise(question);
      if (S(question).length < 1) return null;
      const tokens = tokenise(nq);

      // 0. greetings and small talk. A person typing "hi" is starting a
      //    conversation, not asking an unanswerable question — refusing them
      //    is just rude.
      const small = smallTalk(nq);
      if (small) return small;

      const mentioned = ctx.countryNames ? findCountries(nq, ctx.countryNames) : [];
      const chunkScores = CHUNKS.map(c => ({ c, s: scoreChunk(c, nq, tokens) }))
        .sort((a, b) => b.s - a.s);
      const top = chunkScores[0];

      // 1a. two or more countries -> a comparison, which is a different answer
      //     shape entirely: side by side, then a verdict.
      if (mentioned.length >= 2 && ctx.compareAnswer && isComparison(nq, mentioned.length)) {
        const cmp = ctx.compareAnswer(mentioned.slice(0, 3));
        if (cmp) return { ...cmp, country: mentioned[0], countries: mentioned.slice(0, 3), source: "knowledge" };
      }

      // 1b. a single country — the page should follow it
      const country = mentioned.length ? mentioned[0] : null;

      if (country && ctx.countryAnswer) {
        // if they also clearly asked a topical question, answer both
        const extra = top && top.s >= 12 ? top.c : null;
        const ca = ctx.countryAnswer(country);
        if (ca) {
          return {
            title: ca.title,
            html: ca.html + (extra ? `<hr>${extra.html}` : ""),
            chips: ca.chips,
            country,
            source: "knowledge",
          };
        }
      }

      // 2. a glossary term, if the question looks definitional
      const term = findTerm(nq);
      const definitional = /\b(what is|what does|what are|meaning|means|define|explain)\b/.test(nq);
      // Only hand back a bare definition when the question really is asking
      // "what does X mean". "tell me about maternal anaemia" contains a glossary
      // term but wants the topic, so a strong chunk match always wins.
      if (term && (definitional || ((tokens.length <= 2 || !top || top.s < 6) && (!top || top.s < 12)))) {
        return {
          title: "Definition",
          html: "<p>" + TERMS[term] + "</p>",
          chips: ["What is this project about?", "What are the limitations?"],
          source: "knowledge",
        };
      }

      // 3. best-matching chunk
      if (top && top.s >= 6) {
        const second = chunkScores[1];
        const also = second && second.s >= top.s * 0.72 && second.s >= 12 ? second.c : null;
        return {
          title: top.c.title,
          html: top.c.html + (also ? `<hr><h4>${also.title}</h4>${also.html}` : ""),
          chips: top.c.chips || [],
          source: "knowledge",
        };
      }

      // 4. nothing matched — be honest and offer routes
      return {
        title: "I don't have that one",
        html: `<p>I couldn't match that to anything in the project's knowledge base, and I
          won't invent an answer. Here's what I can cover in detail:</p>
        <ul>
          <li>The question, the method, and all eight findings</li>
          <li>All five data sources, volumes and licences</li>
          <li>The seven steps, the SQL, the statistics</li>
          <li>Every data quality issue and every limitation</li>
          <li>Any of the 165 countries — just name it</li>
          <li>Any term or unit on the page</li>
        </ul>`,
        chips: ["What is this project about?", "What techniques did you use?",
          "What are the data sources?", "What are the limitations?"],
        source: "knowledge",
        unmatched: true,
      };
    },
  };

  if (typeof window !== "undefined") window.HungerKB = API;
  if (typeof module !== "undefined" && module.exports) module.exports = API;
})();
