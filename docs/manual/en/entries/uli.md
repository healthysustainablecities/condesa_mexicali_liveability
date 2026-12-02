# Mexicali Urban Liveability Index

[← Back to contents](../README.md)

> Average of the Mexicali Urban Liveability Index's domain scores, each summarising its sub-indicators scored from 0 (a floor) to 100 (a target), less a penalty for variation across domains that rewards balanced performance. On a scale of 0 to 100.

The Urban Liveability Index draws on the Adjusted Mazziotta-Pareto Index (AMPI): each sub-indicator is scored between fixed goalposts, from 0 at a floor (for example, no school within reach) to 100 at a target (one at the door), so that scores share one scale and do not depend on the study region average. Each domain is the weighted mean of its sub-indicators less a penalty for imbalance between them, and the index is likewise the mean of the domains less a penalty for imbalance between domains. A sub-indicator bearing on several domains counts an equal share of its weight in each (a third in each of three), so that in all it weighs no more than one in a single domain. Scored at sample points along the pedestrian network, and averaged to grid cells and, weighted by population, to larger areas. The goalposts are provisional (December 2026); walkability and the heat vulnerability sub-indices remain relative to the city by construction.

The published index: walkability enters attenuated by daytime thermal comfort (`sp_walk_idx_300_tm`), and thermal comfort is not scored separately. See also the variant [Mexicali Urban Liveability Index: Walkability (300 m), without thermal comfort attenuation](uli_plain.md).

## Domains

| Domains | n | Region score: Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|---|
| [Ambient environment](domain_ambient_environment.md) | 8 | 30.4 | 37.3 |
| [Built environment](domain_built_environment.md) | 8 | 39.3 | 10.7 |
| [Economic development](domain_economic_development.md) | 6 | 56.7 | 29.1 |
| [Housing](domain_housing.md) | – | – | – |
| [Mobility and transport](domain_mobility_transport.md) | 10 | 42.6 | 15.1 |
| [Safety and protection](domain_safety.md) | 5 | 63.9 | 28.5 |
| [Social infrastructure](domain_social_infrastructure.md) | 13 | 27.2 | 3.9 |
| [Sociodemographic characteristics](domain_sociodemographics.md) | – | – | – |

## Method: theory

```python
# Each indicator is held within its fixed goalposts and scored from 70 at the low goalpost to 130 at the high one, reversed where lower is better (R11).
value = min(max(value, low_goalpost), high_goalpost)
score = 70 + 60 * (value - low_goalpost) / (high_goalpost - low_goalpost)

# Each domain combines its indicators by the Mazziotta–Pareto formula, each counting by its weight (1) times its share (R12).
domain_score = mazziotta_pareto(its_indicator_scores, weight_times_share)

# The index combines the six scored domains the same way, each with a weight of 1 (R12).
index_score = mazziotta_pareto(domain_scores, domain_weights)

# It is reported on 0–100, where 70 becomes 0 and 130 becomes 100 (R12).
reported_score = (index_score - 70) / 0.6
```

`mazziotta_pareto()` is the mean score less a penalty that grows with how unequal the scores are: spread × coefficient of variation, that is, the weighted standard deviation times that same deviation as a proportion of the mean (R12).

Every weight is 1: the published index is unweighted, as in Higgs et al. (2019). The *share* is this index's own device, not Mazziotta and Pareto's: an indicator counted in several domains counts ½ in each of two, ⅓ in each of three, so that it counts once in all. An indicator in a domain with few members therefore counts for more in the index (1.7% to 6.2%, its effective weight). The dashboard's custom weights are described in R12; recalculating small areas with user weights, for Reimagina Urbano, in R15.

**Recipes:** [R10. Transforms: soft thresholds and stepped ladders](../03_recipes.md#r10), [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14), [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

## Method: practice

**Configuration:** [`MX_Mexicali_2025_ULI.yml:1019`](../../data/MX_Mexicali_2025_ULI.yml#L1019); [`MX_Mexicali_2025_ULI_composite_uli_parameters.yml`](../../data/MX_Mexicali_2025_ULI_composite_uli_parameters.yml)

**Code (GHSCI):** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2256`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2256) `propagate()`

## Recalculation (Reimagina Urbano)

With the fixed goalposts of the parameters file (`min` and `max`, R14), a new value is held between them and scored `70 + 60 × (value − min) / (max − min)` where higher is better, or `130 − 60 × (value − min) / (max − min)` where lower is better; the domain and index are recomputed by R12 and reported on 0–100 (`(score − 70) / 0.6`). Because the goalposts do not change, a scenario is compared with the baseline on the same scale, and no other area moves.

A tool that recalculates manzanas or lots with weights the user chooses scores each area from its averages, against the same fixed goalposts (R15). Weights apply to the six domains only, the formula is unchanged, and R15 gives a worked example, a reference implementation and test values.

[R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14) · [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region score (`uli`) | 41.4 | 19.7 |
| Region score (`uli_mean`) | 43.3 | 21.1 |
| Region score (`uli_penalty`) | 1.96 | 1.39 |
| Areas with a value | 14,145 of 14,252 manzanas | 12,186 of 14,988 lots |
| Median (P25–P75), weighted | 40.9 (34.4 – 46.4) | 20.6 (14.6 – 23.3) |
| Range | 11.2 – 68.3 | 7.6 – 35.6 |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- On the 0–100 scale, the study region (Mexicali with Condesa) scores 41.4 and Condesa 19.7. Each indicator is scored between fixed, provisional goalposts, from 0 at a floor to 100 at a target (R11). The penalty measures imbalance between domains (`_penalty`), in points of the same scale.

## Map

![Mexicali Urban Liveability Index](../../figures/en/uli.png)

*Map. Mexicali Urban Liveability Index: score by manzana across the study region and by lot in Condesa (inset), from 0 (a floor) to 100 (a target), against fixed, provisional goalposts; higher is better.*

## Sources declared in the configuration

- Mazziotta, M. & Pareto, A. (2018) Measuring well-being over time: the Adjusted Mazziotta-Pareto Index versus other non-compensatory indices. Social Indicators Research 136, 967-976.
- Mazziotta, M. & Pareto, A. (2022) Weighted composite indices: the case of the Mazziotta-Pareto Index. Rivista Italiana di Economia Demografia e Statistica 76(4), 17-26.
- Higgs, C. et al. (2019) The Urban Liveability Index: developing a policy-relevant urban liveability composite measure and evaluating associations with transport mode choice. International Journal of Health Geographics 18, 14.
- OECD & JRC (2008) Handbook on Constructing Composite Indicators: Methodology and User Guide. OECD Publishing, Paris.
- Population: GHS-POP R2023A (JRC) and INEGI Censo 2020; Condesa lots at an assumed 3.2 residents each.

## Caveats and open questions

- The index is provisional: the indicators in each domain and how it is calculated are still under review.
