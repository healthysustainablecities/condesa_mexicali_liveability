# Social infrastructure

[← Back to contents](../README.md)

> The network of public facilities that supports social interaction, cohesion and collective well-being.

## Subdomains

- **Public services.** Set of essential government or community facilities, equipment, networks and services oriented toward well-being, urban management and support for daily life; their availability, coverage and proper operation ensure dignified, safe and equitable conditions for the population in the urban environment.
- **Health and healthcare.** Facilities and health services that contribute to residents’ physical and mental well-being.
- **Community, culture and recreation.** Cultural spaces, heritage sites and community events that foster identity and a sense of belonging.
- **Education.** Educational institutions, from early childhood through higher education, that support human development and social mobility.

## Indicators of the domain

| Indicator | Subdomain | Share | Effective weight | Better when |
|---|---|---|---|---|
| [Walkability (300 m), attenuated by thermal comfort](walkability.md) | Public services | 33% | 3.7% | higher |
| [250 m or more from petrol stations](petrol_250m.md) | Public services | 33% | 3.6% | higher |
| [Convenience stores within 300 m](convenience.md) | Public services | 33% | 3.6% | higher |
| [Fresh food diversity within 500 m](div_fresh_food_500m.md) | Public services | 33% | 3.6% | higher |
| [Fresh food within 300 m](fresh_food.md) | Public services | 33% | 3.6% | higher |
| [Community, culture and recreation diversity within 500 m](div_ccr_500m.md) | Community, culture and recreation | 100% | 1.7% | higher |
| [Community, culture and recreation within 300 m](ccr_any.md) | Community, culture and recreation | 100% | 1.7% | higher |
| [Care service diversity within 500 m](div_care_500m.md) | Public services | 100% | 1.7% | higher |
| [Care services within 300 m](care_support.md) | Public services | 100% | 1.7% | higher |
| [Education diversity within 500 m](div_education_500m.md) | Education | 100% | 1.7% | higher |
| [Health service diversity within 500 m](div_health_500m.md) | Health and healthcare | 100% | 1.7% | higher |
| [Primary healthcare within 300 m](primary_healthcare.md) | Health and healthcare | 100% | 1.7% | higher |
| [Primary schools within 300 m](primary_school.md) | Education | 100% | 1.7% | higher |

## Method: theory

The domain score is the weighted Mazziotta–Pareto composite of its indicators' normalised scores (R12): each indicator weighs `weight × share`, normalised over the indicators with a value (the weight is 1 for every indicator; the share is ½ for an indicator counted in two domains and ⅓ in three, so that it counts once in all). The score is the weighted mean score less a penalty for imbalance, the spread (weighted standard deviation) times the spread as a proportion of the mean, and is reported on 0–100. In the `uli_plain` variant walkability is not attenuated and, in the ambient environment, thermal comfort is activated.

**Recipes:** [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14), [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

**Code (GHSCI):** [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region score (`uli`) | 27.2 | 3.9 |
| Region score (`uli_plain`) | 27.7 | 4.6 |
| Areas with a value | 14,216 of 14,252 manzanas | 13,265 of 14,988 lots |
| Median (P25–P75), weighted | 23.1 (12.0 – 34.9) | 2.6 (1.4 – 3.9) |
| Range | 0.3 – 82.2 | 0.7 – 37.3 |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- On the 0–100 scale, the study region scores 27.2 and Condesa 3.9.

## Map

![Social infrastructure](../../figures/en/domain_social_infrastructure.png)

*Map. Social infrastructure: score by manzana across the study region and by lot in Condesa (inset), from 0 (a floor) to 100 (a target), against fixed, provisional goalposts; higher is better.*
