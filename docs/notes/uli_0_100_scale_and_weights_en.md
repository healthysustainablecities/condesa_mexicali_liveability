# The Urban Liveability Index on a 0–100 scale, with user weights

*A feasibility note for the funders and the ReImagina team. Draft for review, 1 December 2026. The goalposts marked "judgement" are proposals awaiting the team's confirmation.*

## Summary

- **Feasible.** The ULI can be reported on a 0–100 scale within its existing method. The Mazziotta–Pareto approach the index draws on was designed for exactly this case, in its basic "adjusted" form (AMPI): each indicator is scored against fixed goalposts rather than against the study region's average.
- **What 0 and 100 mean.** On every indicator, 0 is the floor (for example, no school within reach) and 100 the target (one at the door). The index is the average across domains, less a penalty for imbalance. It reaches 100 only where every indicator meets its target, and 0 only where every indicator is at its floor.
- **No reference region.** Mexicali as a whole, Condesa, and every AGEB, manzana and lot are scored on the same scale, and no score depends on any other area. In this prototype the study region scores **41.6** and Condesa **19.7**. On today's relative scale they score +1.0 and −13.8 points.
- **Areas keep their order.** The ranking of areas hardly changes: the rank correlation with today's scores is 0.99 for manzanas and lots. What changes is what a number means.
- **Weights.** Users can change the importance of the six domains, as on AARP's Livability Index. The formula stays the same, and a weight of 0 sets a domain aside. In this prototype, doubling or removing a single domain moves the study region's score by up to about 4 points.
- **Cost.** The choice of goalposts becomes the main value judgement, in place of "compared with the study region average". Three indicators need goalposts set by judgement, and walkability should be redefined so that it is no longer relative to Mexicali (a sum of z-scores, entered as its rank within the city).

## 1. How the ULI is calculated today, and where "weight" and "share" come from

| Step | 2019 ULI (Higgs et al.) | Mexicali ULI today |
|---|---|---|
| Score each indicator | z-score: 100 ± 10 × (x − mean)/SD | AMPI: 100 ± 60 × (x − Ref)/(Max − Min), where Ref is the study region mean and Max − Min is the observed range |
| Combine | one flat set of 7 indicators: mean − SD²/mean | two levels: indicators → 6 domains → index, each as mean − SD²/mean |
| Weights | none | the weighted form (Mazziotta & Pareto 2022), with **every weight 1** |
| Report | 100 = city average | 0 = study region average (score − 100) |

- **The formula.** Both versions use the same Mazziotta–Pareto formula. The average of the scores is reduced by a penalty that grows with how unequal they are. A place that does well on everything therefore scores higher than one that does very well on some things and badly on others, even when their averages are the same.
- **"Weight".** Mazziotta and Pareto (2022) generalise the mean and SD to weighted ones. With every weight equal to 1, which is how the index is published, this is exactly the 2019 formula. The weights exist so that a user can change them, but the published index does not use them.
- **"Share".** This is our own device, not part of the 2019 paper or of Mazziotta and Pareto. The project's indicator sheet places some indicators in more than one domain; walkability, for example, counts towards built environment, mobility and transport, and social infrastructure. To keep such an indicator from counting more than one in a single domain, it counts a third in each of three domains (½ in each of two). This is the same as giving it weight ⅓ in each.
- **"Effective weight".** Because the six domains count equally, an indicator in a domain with few members counts for more in the index than one in a crowded domain. Each indicator's resulting share of the index is its effective weight; in Mexicali these range from 1.7% to 6.2%. This is a consequence of the domain structure, not a setting.
- **The dashboard's custom weights** multiply these weights: each domain and each indicator can be set from 0 to 3. The dashboard recalculates from each area's average indicator scores, whereas the published index averages the scores of the sample points within an area. The two are almost identical for small areas (median difference 0.4 points for manzanas and 0.0 for lots), so the dashboard labels its result exploratory.

## 2. The proposed 0–100 index

**Step 1. Score each indicator against fixed goalposts.** This is the basic AMPI (Mazziotta & Pareto 2016, 2018). A value beyond a goalpost is capped at it.

```text
r = 70 + 60 × (x − Min) / (Max − Min)      where higher is better
r = 130 − 60 × (x − Min) / (Max − Min)     where lower is better
```

**Step 2. Combine, unchanged.** Each domain is the weighted mean of its indicators' r, less SD²/mean, and the index is the same over the six domains. This is calculated on the 70–130 scale, as Mazziotta and Pareto intend.

**Step 3. Report on 0–100.** Domain and index scores, and each indicator's score, are relabelled linearly:

```text
score = (r − 70) / 0.6
```

Equivalently, from 0–100 scores with weighted mean M and standard deviation S:

```text
score = M − 0.6 × S² / (70 + 0.6 × M)
```

- **A rule for implementers.** Never apply "mean − SD²/mean" directly to 0–100 scores. For low scores the penalty becomes enormous. The formula above is the correct one on 0–100.
- **Bounds.** With scores capped at the goalposts, the result always lies between 0 and 100. It equals the plain average when the domains are balanced.

**Step 4. Small areas and regions.**
- **Manzanas and lots.** Score each manzana or lot from its average indicator values. These must be averages of the indicator as it is scored: for example, the average soft-threshold access to a school, not the average distance to one.
- **Larger areas.** Mexicali, Condesa, an AGEB or a subdivision is the population-weighted average of its small areas' scores.
- **Why not score the region's averages directly?** Scoring the average of a whole region flatters it, by 4.3 points for Mexicali and 1.9 for Condesa in this prototype, because averaging over a large area evens out its imbalances before the penalty sees them.

**Step 5. User weights.**
- Give each domain a weight w_d, 1 by default. Only the ratios matter, and 0 removes a domain.
- M and S become the weighted mean and SD of the domain scores, in the same formula. A down-weighted weak domain therefore both pulls the average less and adds less to the penalty.
- Indicator weights stay fixed (1, with the shares above), so that the index keeps its meaning while users express what matters to them. This mirrors AARP's seven category sliders.

**Recalculating a scenario.** Change an area's indicator values and repeat steps 1–5. The goalposts are fixed, so no other area's score moves, and the baseline should be scored in exactly the same way. The manual's recipe R15 sets this out with a worked example and test values.

## 3. Proposed goalposts

| Indicators | Min → Max | Basis |
|---|---|---|
| Access within a threshold (parks, public transport, fresh food, convenience, schools, primary health care, care, community/culture/recreation, police, fire, low-stress cycling to food) | 0 → 1 | the soft-threshold access score: 0 = none within reach, 1 = at the door |
| Diversity (fresh food, education, health, care, community/culture/recreation, jobs) | 0 → 1 | the share of kinds present |
| Large public green space; ≥250 m from a petrol station; manufacturing within 1 km | 0 → 1 | shares of the population or access scores |
| Natural blue space | 60 → 100 | the project's ladder for arid cities |
| GUHVI heat exposure, sensitivity, adaptive capability | 0 → 100 | the sub-index's own scale, but see below |
| Vegetation (NDVI) | 0 → 0.3 | **judgement:** bare or sealed → moderate vegetation, a reachable target for an arid city |
| Major roads within 300 m (lower is better) | 0 → 4 km | **judgement:** none → about the study region's 95th percentile |
| Block perimeter (lower is better) | 400 m → 2 km | **judgement:** a 100 m block → a superblock |
| Walkability | 0 → 1 | **to redefine:** see below |

Two indicators are still relative by construction:
- **The GUHVI sub-indices** run from the city's minimum to its maximum (observed exactly 0 and 100).
- **Walkability** is itself a sum of z-scores (daily living destinations within 300 m, population density and intersection density), each relative to Mexicali's mean and standard deviation. The ULI takes that sum's percentile rank within Mexicali (0–1) and attenuates it by thermal comfort, reducing it by up to half at the hottest locations.

We propose replacing walkability with an absolute form that keeps the same thermal attenuation, which already uses fixed bounds (30–50 °C). It would be the mean of three components, each capped at 1:
- daily living destinations within 300 m (out of 3);
- population density against 5,700 per km²;
- intersection density against 100 per km².

The two density thresholds are the Lancet Global Health 2022 values for walking, still to be verified. In this prototype that change moves the study region by +0.1 and Condesa by −1.2 points.

## 4. Illustrative results

These were calculated from the published September 2026 results, without the database, so they are illustrative.

| | Today (points from the study region average) | 0–100 |
|---|---|---|
| Study region (Mexicali with Condesa) | +1.0 | **41.6** |
| Condesa | −13.8 | **19.7** |
| Manzanas, median (P5–P95) | | 41.0 (22.1–55.2) |
| Condesa lots, median (P5–P95) | | 20.7 (11.5–27.8) |

| Domain (0–100) | Study region | Condesa |
|---|---|---|
| Ambient environment | 30.5 | 37.3 |
| Built environment | 39.4 | 10.7 |
| Economic development | 56.9 | 29.3 |
| Mobility and transport | 42.8 | 15.2 |
| Safety and protection | 64.0 | 28.5 |
| Social infrastructure | 27.6 | 4.0 |

**Sensitivity.**
- **Domain weights.** Doubling one domain's weight moves the study region by −2.3 to +2.8 points. Removing one moves it by −3.6 to +3.4. Condesa moves by similar amounts.
- **Judgement-based goalposts.** NDVI 0.2 or 0.5, major roads 2.5 or 6 km, and block perimeter 1.5 or 3 km each move either region by at most 1.2 points.

## 5. What changes in interpretation

1. **A score is distance travelled towards a target, not position in the city.** "Condesa scores 20" means its residents' surroundings meet about a fifth of the target profile across the domains. It is no longer "14 points below the Mexicali average".
2. **Goalposts become the value judgement.** Today, the reference is "the study region average". Under the proposal it is "what counts as none and what counts as enough". The goalposts should be agreed, published and then frozen. Changing them later changes every score.
3. **Scores can be compared over time and between places** scored with the same goalposts. This is what the AMPI was designed for. An improvement shows as a higher score, rather than as a shift in a relative position.
4. **Scores are lower and less spread.** Most of the city falls between 20 and 55. Indicators where almost everyone is far from the target, such as public transport within 300 m, now pull scores down everywhere rather than cancelling out against the average. That is informative, but less discriminating within the city.
5. **Nothing counts beyond a target.** Capping at the goalpost means that, once a need is met, more of the same earns nothing. This is deliberate, and consistent with the soft thresholds already used for access.
6. **A score of 50 is not "average".** AARP's scale is relative: its 50 is the average US community. A 0–100 scale cannot be both absolute and centred on the average, unless the goalposts are set from a broad reference population such as many cities. The relative reading can still be shown alongside, for example "Condesa: 19.7 (Mexicali: 41.6)".
7. **Weights express priorities, not facts.** The default index (equal domains) should remain the published one. Weighted results should be labelled as the user's own view.

## 6. Next steps

1. The team confirms or amends the goalposts, especially the three set by judgement, and the redefinition of walkability.
2. GHSCI adds the 0–100 option, with fixed goalposts, a midpoint reference and capping. The index is then re-scored at sample points and published alongside the current one.
3. The manual adds recipe R15, "Recalculating with user weights on a 0–100 scale", with a worked example and test values (`uli_100_test_vectors.csv`) against which an implementation can be checked.

## References

- Higgs, C. et al. (2019) The Urban Liveability Index. *International Journal of Health Geographics* 18:14.
- Mazziotta, M. & Pareto, A. (2016) On a generalized non-compensatory composite index for measuring socio-economic phenomena. *Social Indicators Research* 127, 983–1003.
- Mazziotta, M. & Pareto, A. (2018) Measuring well-being over time: the Adjusted Mazziotta–Pareto Index versus other non-compensatory indices. *Social Indicators Research* 136, 967–976.
- Mazziotta, M. & Pareto, A. (2022) Weighted composite indices: the case of the Mazziotta–Pareto Index. *RIEDS* 76(4), 17–26.
- AARP Livability Index: livabilityindex.aarp.org.
