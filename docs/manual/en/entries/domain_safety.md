# Safety and protection

[← Back to contents](../README.md)

> Conditions in the urban environment that allow residents to move freely and participate in public life without fear of crime, violence or traffic accidents.

## Subdomains

- **Personal safety.** Conditions in the urban environment related to crime incidence and the presence of public and surveillance services that determine the degree of people’s physical protection, reduce exposure to crime and promote peace of mind in public space.
- **Road safety.** Characteristics and conditions of road and pedestrian infrastructure designed to prevent traffic crashes, protecting the physical integrity of pedestrians, cyclists and drivers travelling through the city.
- **Risks.** Population exposure and vulnerability to natural or human-caused hazards, such as earthquakes, flooding, extreme heat, fire and adverse climate events, as well as the urban environment’s capacity to mitigate their impacts and safeguard the community.

## Indicators of the domain

| Indicator | Subdomain | Share | Effective weight | Better when |
|---|---|---|---|---|
| [Proximity to major roads](major_roads.md) | Road safety | 50% | 5.9% | lower |
| [Food within 1.5 km by low-stress cycling](cycle_low_stress_food.md) | Road safety | 33% | 6.2% | higher |
| [Block size (perimeter)](block_size.md) | Road safety | 33% | 6.2% | lower |
| [Fire station within 3 km](fire_3km.md) | Risks | 33% | 6.2% | higher |
| [Police station within 2 km](police_2km.md) | Personal safety | 33% | 6.2% | higher |

## Method: theory

The domain score is the weighted Mazziotta–Pareto composite of its indicators' normalised scores (R12): each indicator weighs `weight × share`, normalised over the indicators with a value (the weight is 1 for every indicator; the share is ½ for an indicator counted in two domains and ⅓ in three, so that it counts once in all). The score is the weighted mean score less a penalty for imbalance, the spread (weighted standard deviation) times the spread as a proportion of the mean, and is reported on 0–100. In the `uli_plain` variant walkability is not attenuated and, in the ambient environment, thermal comfort is activated.

**Recipes:** [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14), [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

**Code (GHSCI):** [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region score (`uli`) | 63.9 | 28.5 |
| Region score (`uli_plain`) | 63.9 | 28.5 |
| Areas with a value | 14,216 of 14,252 manzanas | 12,862 of 14,988 lots |
| Median (P25–P75), weighted | 65.3 (51.6 – 76.0) | 27.7 (25.5 – 29.5) |
| Range | 12.8 – 98.3 | 13.5 – 51.0 |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- On the 0–100 scale, the study region scores 63.9 and Condesa 28.5.

## Map

![Safety and protection](../../figures/en/domain_safety.png)

*Map. Safety and protection: score by manzana across the study region and by lot in Condesa (inset), from 0 (a floor) to 100 (a target), against fixed, provisional goalposts; higher is better.*
