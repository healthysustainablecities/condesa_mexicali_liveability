# Mobility and transport

[← Back to contents](../README.md)

> Networks and systems that enable efficient travel between home, work and services.

## Subdomains

- **Public transport.** Public transport systems that connect residents with work, education and services.
- **Active mobility.** Urban environment conditions that facilitate non-motorised travel, on foot and by bicycle, such as connected, permeable and well-designed street networks.

## Indicators of the domain

| Indicator | Subdomain | Share | Effective weight | Better when |
|---|---|---|---|---|
| [Food within 1.5 km by low-stress cycling](cycle_low_stress_food.md) | Active mobility | 33% | 6.2% | higher |
| [Block size (perimeter)](block_size.md) | Active mobility | 33% | 6.2% | lower |
| [Fire station within 3 km](fire_3km.md) |  | 33% | 6.2% | higher |
| [Police station within 2 km](police_2km.md) |  | 33% | 6.2% | higher |
| [Walkability (300 m), attenuated by thermal comfort](walkability.md) | Active mobility | 33% | 3.7% | higher |
| [250 m or more from petrol stations](petrol_250m.md) |  | 33% | 3.6% | higher |
| [Convenience stores within 300 m](convenience.md) | Active mobility | 33% | 3.6% | higher |
| [Fresh food diversity within 500 m](div_fresh_food_500m.md) | Active mobility | 33% | 3.6% | higher |
| [Fresh food within 300 m](fresh_food.md) | Active mobility | 33% | 3.6% | higher |
| [Public transport within 300 m](public_transport.md) | Public transport | 100% | 4.2% | higher |

## Method: theory

The domain score is the weighted Mazziotta–Pareto composite of its indicators' normalised scores (R12): each indicator weighs `weight × share`, normalised over the indicators with a value (the weight is 1 for every indicator; the share is ½ for an indicator counted in two domains and ⅓ in three, so that it counts once in all). The score is the weighted mean score less a penalty for imbalance, the spread (weighted standard deviation) times the spread as a proportion of the mean, and is reported on 0–100. In the `uli_plain` variant walkability is not attenuated and, in the ambient environment, thermal comfort is activated.

**Recipes:** [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14), [R15. Recalculating small areas with user weights](../03_recipes.md#r15)

**Code (GHSCI):** [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region score (`uli`) | 42.6 | 15.1 |
| Region score (`uli_plain`) | 44.2 | 17.2 |
| Areas with a value | 14,216 of 14,252 manzanas | 12,862 of 14,988 lots |
| Median (P25–P75), weighted | 41.9 (33.4 – 48.7) | 14.1 (12.3 – 19.0) |
| Range | 2.4 – 91.0 | 3.6 – 29.6 |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- On the 0–100 scale, the study region scores 42.6 and Condesa 15.1.

## Map

![Mobility and transport](../../figures/en/domain_mobility_transport.png)

*Map. Mobility and transport: score by manzana across the study region and by lot in Condesa (inset), from 0 (a floor) to 100 (a target), against fixed, provisional goalposts; higher is better.*
