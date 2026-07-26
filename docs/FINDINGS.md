# Findings

**The question:** if a country grows more food than its people need to eat, why are its
children still starving?

**The answer:** because child wasting is not caused by a shortage of food. It is caused
by the nutritional state of mothers — and it is inherited.

---

## Summary of findings

| # | Finding | Evidence |
|---|---|---|
| 1 | Stunting and wasting have **different causes** | Income & sanitation: p<0.01 for stunting, **not significant** for wasting (p=0.24, p=0.38) |
| 2 | Food production has **no relationship** with child wasting | r = −0.028; adding it to the model *lowers* adjusted R² |
| 3 | **Maternal factors dominate** child wasting | Low birthweight +1.65***, maternal anaemia +1.36***, n=125 |
| 4 | India is the world's **largest unexplained case** | +7.9 pp above prediction — rank #1 of 125 countries |
| 5 | Only **anaemia** separates countries that beat their odds | 13 of 15 characteristics show no significant difference |
| 6 | The intergenerational loop **closes** | Every link p<0.001; strongest r=+0.817 |
| 7 | India protects calories and **abandons nutrition** | Cereals swing 4 pp/year; vegetables swing 56 pp |
| 8 | World hunger **reversed in 2017** | 593M → 707M, +100 million people |

---

## 1. Stunting and wasting are different diseases

The two standard measures of child undernutrition get used interchangeably. They should not be.

- **Stunting** — low height-for-age. Chronic, cumulative, largely irreversible after age two.
- **Wasting** — low weight-for-height. Acute, recent, immediately life-threatening.

Running the same four predictors against each, on a 125-country cross-section of the most
recent real survey per country:

| Predictor | → Stunting | → Wasting |
|---|---|---|
| GDP per capita (log) | **−3.82** *** | +0.48 ns |
| Sanitation access | **−3.89** *** | −0.31 ns |
| Low birthweight | **+2.90** *** | **+1.65** *** |
| Rural population | +1.67 * | **+1.13** *** |
| **R²** | **0.696** | 0.475 |

*Standardised coefficients — change in prevalence (pp) per 1 SD of the driver.*

**Income and sanitation are highly significant for stunting and statistically invisible for
wasting.** A country can grow its economy, build toilets, cut stunting — and see no
improvement in wasting whatsoever.

This is a correction to the bivariate picture. Simple correlation showed sanitation at
r = −0.653 with wasting, which looks decisive. Controlling for income kills it. Sanitation
was proxying for development. **This is why bivariate correlations are hypotheses, not findings.**

### India demonstrates the split

| | 2006 | 2020 | Change |
|---|---|---|---|
| GDP per capita (PPP) | $4,011 | $7,187 | **+79%** |
| Stunting | 47.8% | 35.5% | −26% |
| Underweight | 43.5% | 31.5% | −28% |
| **Wasting** | **20.0%** | **18.7%** | **−7%** |

Fourteen years, an economy that grew by four-fifths, stunting down a quarter — and wasting
essentially unchanged.

---

## 2. Food production is statistically irrelevant

Model 3 adds the FAO food production index to the baseline specification:

```
food_production_index    coef −0.235    p = 0.384    ns
baseline    adj R² = 0.458
+ production adj R² = 0.445    ← the model gets WORSE
```

Bivariate correlation with wasting: **r = −0.028**. Effectively zero.

**Producing more food does not reduce child wasting.** This is the single most
consequential finding in the project, because increasing production is where most
agricultural policy money goes.

### The paradox, quantified

Twenty countries have a positive calorie surplus *and* child wasting above 8%. India leads:

| | Value |
|---|---|
| Calorie supply | 2,663 kcal/day |
| Calorie requirement | 2,336 kcal/day |
| **Surplus** | **+327 kcal/day** |
| Undernourishment | 12.0% (not in the global top 12) |
| **Child wasting** | **18.7%** (highest in the world on current data) |

India's surplus grew **8× between 2015 and 2023**. Hunger did not follow it down.

---

## 3. What actually drives wasting: the mother

Adding maternal indicators lifts the wasting model from R² 0.475 to **0.590** — and income
drops out entirely.

| Predictor | Coefficient | p |
|---|---|---|
| **Anaemia in pregnancy** | **+1.687** | <0.001 |
| **Low birthweight** | **+1.668** | <0.001 |
| Adolescent fertility | −0.863 | 0.020 |
| Female secondary enrolment | −0.232 | 0.564 |
| **GDP per capita** | **+0.123** | **0.800** |

Income is not merely weak here. It is **nothing** (p=0.80).

The same specification against stunting behaves oppositely — GDP significant (p=0.028),
maternal anaemia not (p=0.811). **Maternal anaemia drives wasting and not stunting;
income drives stunting and not wasting.** A clean dissociation.

> ⚠️ **On the negative adolescent-fertility coefficient.** More teen pregnancy appearing to
> mean *less* wasting is not credible as a causal effect. It is a regional confound — teen
> pregnancy concentrates in Sub-Saharan Africa, which has high stunting but comparatively
> low wasting, while South Asia is the reverse. Section 5 tests this directly rather than
> reporting the coefficient at face value.

---

## 4. The intergenerational loop

Every hypothesised link holds, all p<0.001:

```
teen pregnancy   → maternal anaemia    r = +0.637
child marriage   → low birthweight     r = +0.512
maternal anaemia → low birthweight     r = +0.517
low birthweight  → child wasting       r = +0.622
low birthweight  → child stunting      r = +0.598
child anaemia    → child wasting       r = +0.551
women anaemic    → children anaemic    r = +0.817   ← strongest in the project
```

**Hunger in this data is not an annual event. It is inherited.** An undernourished girl
becomes an undernourished mother, delivers a small baby, and that baby becomes a wasted
child. The loop closes.

### India's life course

| Life stage | India | World median | |
|---|---|---|---|
| Girls married before 18 | 25.3% | 21.6% | worse |
| Adolescent births /1,000 | **14.4** | 46.8 | **much better** |
| Women anaemic | **52.6%** | 25.7% | **2.0× worse** |
| Pregnant women anaemic | 46.9% | 29.7% | worse |
| Antenatal care | 79.3% | 95.3% | worse |
| Babies born underweight | **27.4%** | 10.6% | **2.6× worse** |
| Exclusively breastfed | **63.7%** | 42.8% | **better** |
| Children wasted | 18.7% | 3.5% | 5.3× worse |
| Children stunted | 35.5% | 14.1% | worse |
| Children anaemic | 53.4% | 31.7% | worse |

India does **well** on teenage pregnancy and breastfeeding — the two things most commonly
blamed. It fails catastrophically on **women's own nutritional status**.

---

## 5. India is the world's largest unexplained case

Predicting each country's wasting from its own drivers and measuring the miss:

```
India   actual      18.7%
        predicted   10.8%
        residual    +7.9 pp     ← RANK #1 OF 125 COUNTRIES
```

Adding region controls raises R² from 0.475 to 0.600. The regional effects, measured
against a Sub-Saharan Africa baseline:

| Region | Effect on wasting | p |
|---|---|---|
| **South Asia** | **+2.88 pp** | **0.010** |
| East Asia & Pacific | +1.50 pp | 0.030 |
| Europe & Central Asia | +0.34 pp | 0.634 |
| Middle East & N. Africa | −0.35 pp | 0.648 |
| Latin America | −1.47 pp | 0.028 |

**South Asia carries a significant wasting penalty over Africa even after controlling for
income, sanitation, birthweight and rural share.** This is the pattern the nutrition
literature calls the *Asian Enigma*, and this analysis reproduces it independently.

Meanwhile the best over-performers are mostly African and mostly poorer than India:
Rwanda (1.1% actual vs 4.6% predicted), Malawi, Lesotho, Eswatini, Liberia, Mozambique.

---

## 6. Only anaemia separates winners from losers

Comparing the top quartile of over-performers against the bottom quartile across fifteen
characteristics:

| Characteristic | Over-performers | Under-performers | p |
|---|---|---|---|
| **Women anaemic** | **22.2%** | **32.3%** | **0.0003** ✅ |
| **Anaemia in pregnancy** | **28.0%** | **36.5%** | **0.0024** ✅ |
| Antenatal care | 94.8% | 90.7% | 0.068 |
| Female literacy | 85.0% | 75.0% | 0.081 |
| Exclusive breastfeeding | 40.5% | 48.9% | 0.101 |
| Maternal mortality | 105 | 152 | 0.219 |
| Cereal share of energy | 46.0% | 50.9% | 0.254 |
| Poverty rate | 18.3% | 21.0% | 0.703 |
| Child marriage | 21.9% | 20.9% | 0.796 |
| Animal protein share | 43.8% | 43.9% | 0.992 |

**Thirteen of fifteen show no significant difference.** Not poverty. Not literacy. Not diet
composition. Not child marriage. **Only anaemia.**

---

## 7. Anaemia is missing from the Global Hunger Index

The GHI has four components: undernourishment, child stunting, child wasting, child
mortality. Anaemia is not among them.

| Model | R² | adj R² |
|---|---|---|
| Baseline | 0.475 | 0.458 |
| **+ child anaemia** | **0.528** | 0.507 (coef +1.771, p=0.0002) |
| **+ women's anaemia** | **0.552** | 0.534 (coef +1.203, p<0.0001) |

Adding women's anaemia explains **an extra 7.7% of variance** in child wasting. The world's
flagship hunger index omits one of its strongest available predictors.

---

## 8. Seasonality confirms the thesis independently

From 495,000 monthly WFP price records, each series rebased to its own long-run mean:

| Commodity group | Seasonal swing |
|---|---|
| **Cereals & tubers** | **~4 pp** — almost flat |
| Pulses & nuts | ~5 pp |
| **Vegetables & fruit** | **56 pp** (−28% April → +28% November) |
| Tomatoes | 91 pp |
| Onions | 61 pp |

India's food policy — PDS, procurement, buffer stocks — holds **cereal prices steady** and
leaves **vegetables to the market**.

The consequence: in the lean season a poor household can still afford rice and **cannot
afford vegetables**. They get calories. They do not get micronutrients.

That produces precisely the country the data describes: low undernourishment (12%),
catastrophic anaemia (53% of children), and the world's highest child wasting.

**Two completely independent analyses — a cross-country regression and a monthly price
series — converge on the same conclusion.** That convergence is the strongest evidence in
the project.

---

## 9. Scale: rates hide where the children are

| | India | Next highest |
|---|---|---|
| **Wasted children** | **22.2 M — 38.3% of world total** | Nigeria 3.9 M |
| **Stunted children** | **37.4 M** | Nigeria 11.4 M |
| **Anaemic women** | **203.5 M** | Pakistan 28.2 M (7.2×) |
| Undernourished people | 142.5 M | Nigeria 51.6 M |

By **rate** India ranks #2 (South Sudan is higher — with 0.4 M children). By **headcount**
it is #1 with 5.7× the runner-up.

**More than one in three of the world's wasted children is Indian.** Rate-based rankings —
which is how the GHI and most reporting present hunger — conceal this entirely.

---

## 10. The world is going backwards

| Year | Undernourished |
|---|---|
| 2001 | 800 M |
| **2017** | **593 M** ← low point |
| 2019 | 625 M |
| **2021** | **707 M** |
| 2023 | 693 M |

Sixteen years of progress, then **+100 million people since 2017**. SDG 2 (Zero Hunger by
2030) is not merely off track; the trend has reversed.

---

## Four types of hunger

K-means on 128 countries across 8 dimensions found four distinct regimes:

| Cluster | n | Profile | Members include |
|---|---|---|---|
| **Post-transition** | 76 | Low hunger, **26% adult obesity** | Malaysia, Thailand, Viet Nam, most of Europe |
| **Chronic poverty** | 25 | Stunting 31.5%, sanitation 29% | Niger, Chad, DR Congo, Ethiopia |
| **Conflict collapse** | 2 | **Undernourishment 50.7%** | Somalia, Central African Republic |
| **Enough food, wrong food** | 25 | Undernourishment only 11.3%, but wasting 8.5%, anaemia 50.8% | **India**, Bangladesh, Indonesia, Nigeria |

India is **not** in the poverty cluster and **not** in the conflict cluster. It belongs to a
distinct regime where calories are adequate and nutrition is not — and within that cluster
it is the extreme case (18.7% wasting vs a cluster mean of 8.5%).

---

## What this implies

1. **Stop treating hunger as a production problem.** Food supply is uncorrelated with child
   wasting. Agricultural output is the wrong lever.
2. **Target women before pregnancy, not children after birth.** The causal chain begins with
   maternal anaemia and ends at a wasted child. Intervening at the child is intervening late.
3. **Separate stunting policy from wasting policy.** They respond to different inputs.
   Income and sanitation for one; maternal nutrition for the other.
4. **Extend price stabilisation beyond cereals.** Protecting calories while leaving
   micronutrients to seasonal markets produces exactly India's outcome.
5. **Add anaemia to hunger indices.** It carries significant independent signal that the
   current four-component GHI discards.
6. **Report headcounts alongside rates.** A 38% share of the global burden is invisible in a
   rate ranking.

---

## Limitations — stated plainly

- **This is correlational.** Strong association, extensively controlled, but not proof of
  causation. Establishing cause requires trials, not a panel.
- **Cross-sectional.** The main models use one observation per country (its most recent real
  survey), so they cannot separate cohort effects from period effects.
- **Survey cadence.** Nutrition surveys run every 3–5 years. India's 18.7% is from a **2020**
  survey — the newest measurement that exists, not a 2025 reading. Every table and dashboard
  in this project carries the measurement year and an explicit data-age flag.
- **Sample sizes vary by model.** Complete-case analysis means n ranges from 88 to 162
  depending on specification. Each model reports its own n.
- **Left-censored FAO values.** 3,287 values published as `<0.1` / `<2.5` are kept at their
  upper bound and logged in `outputs/tables/censored_observations.csv`.
- **Seasonality covers 7 countries.** Enough for a descriptive finding about India;
  **not** enough for a cross-country causal test, which is why none is claimed.
- **One hypothesis was abandoned.** Whether India's wasting is inflated by survey timing
  could not be tested — fieldwork dates aren't available for 125 countries, and DHS/MICS
  surveys deliberately span seasons. It is omitted rather than speculated about.
