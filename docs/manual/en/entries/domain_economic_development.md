# Economic development

[← Back to contents](../README.md)

> Local economic conditions that offer residents opportunities for productive employment, fair income and economic participation.

## Subdomains

- **Food environment.** Presence, proximity and diversity of food retail establishments, such as supermarkets and convenience destinations, that determine the ease and equity with which residents access food supplies in their immediate surroundings.
- **Resources.** Availability, access, coverage and continuous supply of essential energy services and inputs, such as electricity and fuels, needed for productive, commercial and household activities.
- **Economy.** Dynamism and structure of local productive activity, including the presence and distribution of retail, industry and employment sources, which generate job opportunities, income and economic support for the urban population.

## Indicators of the domain

| Indicator | Subdomain | Share | Effective weight | Better when |
|---|---|---|---|---|
| [250 m or more from petrol stations](petrol_250m.md) | Resources | 33% | 3.6% | higher |
| [Convenience stores within 300 m](convenience.md) | Food environment | 33% | 3.6% | higher |
| [Fresh food diversity within 500 m](div_fresh_food_500m.md) | Food environment | 33% | 3.6% | higher |
| [Fresh food within 300 m](fresh_food.md) | Food environment | 33% | 3.6% | higher |
| [Job diversity](job_diversity.md) | Economy | 100% | 5.0% | higher |
| [Manufacturing within 1 km](manufacturing_1000m.md) | Economy | 100% | 5.0% | higher |

## Method: theory

The domain score is the weighted Mazziotta–Pareto composite of its indicators' normalised scores (R12): each indicator weighs `weight × share`, normalised over the indicators with a value (the weight is 1 for every indicator; the share is ½ for an indicator counted in two domains and ⅓ in three, so that it counts once in all). The score is the weighted mean score less a penalty for imbalance, the spread (weighted standard deviation) times the spread as a proportion of the mean, and is reported on 0–100. In the `uli_plain` variant walkability is not attenuated and, in the ambient environment, thermal comfort is activated.

**Recipes:** [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14), [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

**Code (GHSCI):** [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region score (`uli`) | 56.7 | 29.1 |
| Region score (`uli_plain`) | 56.7 | 29.1 |
| Areas with a value | 14,213 of 14,252 manzanas | 12,589 of 14,988 lots |
| Median (P25–P75), weighted | 56.0 (44.8 – 67.3) | 34.8 (8.4 – 43.7) |
| Range | 2.1 – 96.6 | 2.9 – 91.2 |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- On the 0–100 scale, the study region scores 56.7 and Condesa 29.1.

## Map

![Economic development](../../figures/en/domain_economic_development.png)

*Map. Economic development: score by manzana across the study region and by lot in Condesa (inset), from 0 (a floor) to 100 (a target), against fixed, provisional goalposts; higher is better.*
