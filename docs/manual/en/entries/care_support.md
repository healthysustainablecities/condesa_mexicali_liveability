# Care services within 300 m

[← Back to contents](../README.md)

> Walking distance to the nearest care service, scored with a 300 m soft threshold.

## Identity

| | |
|---|---|
| Identifier | `care_support` |
| Core measure (variable sheet) | Health, education and care access |
| Sheet / register ID | – |
| Sample point variable | `sp_walk_nearest_node_denue_care_support` |
| Area variable (measured value) | `avg_walk_dist_denue_care_support` (m) |
| Normalised score | `index_uli__care_support` |
| Domains (share of weight) | [Social infrastructure](domain_social_infrastructure.md) |
| Subdomain | Public services |
| Lens | Proximity |
| Better when | measured value lower (transformed score higher) |
| Effective weight in the index | `uli` 1.7% · `uli_plain` 1.7% |
| Status | Scored in the published index |

## Rationale and interpretation

*Pending: Not recorded in the project register.*

**How to read it.** … of the population live within 300 m of a care service; on average the nearest is … away (lower is better).

**Access to care services** (Health, education and care access; ID –)
- *How to calculate (variable sheet):* USE GHSCI CALCULATION HERE (Average distance (m) along the pedestrian network to the nearest 'denue primary healthcare' (custom destination) (population weighted))

## Data sources

**Sources declared in the configuration:**

- INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.

**Source recorded by GHSCI (data dictionary)** (`avg_walk_dist_denue_care_support`):

- OpenStreetMap: Geofabrik GmbH, 20260815, ODbL, https://download.geofabrik.de/north-america/mexico-latest.osm.pbf, OpenStreetMap Contributors.  Geofabrik GmbH (2026). https://download.geofabrik.de/north-america/mexico-latest.osm.pbf; INEGI, Directorio Estadistico Nacional de Unidades Economicas (DENUE): 2026-05, Terminos de Libre Uso de la Informacion del INEGI, https://www.inegi.org.mx/app/mapa/denue/, INEGI (2026). Directorio Estadistico Nacional de Unidades Economicas (DENUE), mayo 2026. Instituto Nacional de Estadistica y Geografia, Mexico.

**Destination filter:**

- `denue_care_support` (Care and social support services (DENUE)): `MX/INEGI/DENUE_2026/denue_inegi_02_.shp` — Destination filter: `"codigo_act LIKE '623%' OR codigo_act LIKE '624%'"`

**Inputs:** [DENUE destinations by SCIAN code](denue_destinations.md)

## Method: theory

1. Distance along the pedestrian network from each sample point to the nearest destination (R2), censored at the largest band searched (1,500 m): a point with no destination within it has no value.
2. Soft access score (R10), an S-shaped curve that is 0.5 at the threshold: `access = 1 / (1 + exp(steepness × (distance − threshold) / threshold))`, with threshold = 300 m and steepness = 5 (how sharply access falls around the threshold). It is ≈ 0.99 beside the destination and ≈ 0.007 at twice the threshold; a point with no value scores 0.
3. AMPI normalisation (R11) of the access score against fixed goalposts of 0 and 1, then aggregation to domains and index (R12) and to areas (R13).

## Method: practice

**Recipes:** [R1. Sample points and the pedestrian network](../03_recipes.md#r1), [R2. Network distance to the nearest destination, censored](../03_recipes.md#r2), [R10. Transforms: soft thresholds and stepped ladders](../03_recipes.md#r10), [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14)

**Configuration** ([`MX_Mexicali_2025_ULI.yml:1618`](../../data/MX_Mexicali_2025_ULI.yml#L1618)):

```yaml
- variable: sp_walk_nearest_node_denue_care_support
  goalposts: {min: 0, max: 1}
  name: care_support
  domains: [social_infrastructure]
  transform: {soft_threshold: 300}
  group: {es: 'Acceso a salud, educación y cuidados', en: 'Health, education and care access'}
  label: {es: 'Servicios de cuidado a menos de 300 m', en: 'Care services within 300 m'}
  reading: {es: '{access} de la población vive a menos de 300 m de un servicio de cuidado; en promedio, el más cercano está a {value}', en: '{access} of the population live within 300 m of a care service; on average the nearest is {value} away'}
  subdomain: {es: 'Servicios públicos', en: 'Public services'}
  about:
    es: Distancia a pie al servicio de cuidado más cercano, puntuada con un umbral suave de 300 m.
    en: Walking distance to the nearest care service, scored with a 300 m soft threshold.
  sources:
    - 'INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.'
```

[`MX_Mexicali_2025_ULI.yml:508`](../../data/MX_Mexicali_2025_ULI.yml#L508):

```yaml
- {name: denue_care_support, category: care, variant: any, layer: destinations, where: "dest_name = 'denue_care_support'"}
```

**Code (GHSCI):**

- [`process/subprocesses/_accessibility_spec.py:955`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L955) `_banded_distances()`
- [`process/subprocesses/setup_sp.py:938`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L938) `create_full_nodes()`
- [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`
- [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`
- [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

|  | Sample point variable | Transform | Goalposts (scale scored) | observed range | skew / kurt. / tied | Flags |
|---|---|---|---|---|---|---|
| `uli` | sp_walk_nearest_node_denue_care_support | soft access, 300 m threshold, steepness 5 | 0.000 · 0.500 · 1.000 | 0.000 – 0.993 | 1.75 / 1.58 / 19.2% | none |
| `uli_plain` | sp_walk_nearest_node_denue_care_support | soft access, 300 m threshold, steepness 5 | 0.000 · 0.500 · 1.000 | 0.000 – 0.993 | 1.75 / 1.58 / 19.2% | none |

*Goalposts: min · reference (their midpoint, which scores 50) · max (R11). Observed range: the lowest and highest values over the sample points (`inf`, `sup`), for comparison. Skewness measures how lopsided the values are (0 when symmetrical); kurtosis, how common extreme values are (0 for a bell curve); and tied, the share of points sharing the most common value. Flags: `skewed` where skewness is above 2 or below −2 and kurtosis above 3.5; `tied` where at least 90% of points share one value. The steepness sets how sharply soft access falls around the threshold (R10).*

## Recalculation (Reimagina Urbano)

A destination added or removed, or a change to the pedestrian network, changes the distance only at points whose nearest destination changes: a multi-source Dijkstra from the affected destinations, limited to 1,500 m, taking the minimum with the previous distance, suffices.

With the fixed goalposts of the parameters file (`min` and `max`, R14), a new value is held between them and scored `70 + 60 × (value − min) / (max − min)` where higher is better, or `130 − 60 × (value − min) / (max − min)` where lower is better; the domain and index are recomputed by R12 and reported on 0–100 (`(score − 70) / 0.6`). Because the goalposts do not change, a scenario is compared with the baseline on the same scale, and no other area moves.

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region value | 564 m | 1,025 m |
| Region score (`uli`) | +4.1 | −9.5 |
| Areas with a value | 12,813 of 14,252 manzanas | 2,684 of 14,988 lots |
| Median (P25–P75), weighted | 531 m (335 m – 820 m) | 1,039 m (736 m – 1,374 m) |
| Range | 31 m – 2,529 m | 240 m – 1,639 m |
| Nothing within the distance searched | 5.8% | 79.8% |
| Score: median (P25–P75) (`uli`) | −8.0 (−9.7 – +12.5) | −9.7 (−9.7 – −9.7) |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

*A mean distance is taken over the sample points that found a destination within the distance searched; the row "Nothing within the distance searched" gives the share of population in areas that found none.*

- Study region: 22.0% of the population live within 300 m of a care service; on average the nearest is 564 m away.
- Condesa: 0.1% of the population live within 300 m of a care service; on average the nearest is 1,025 m away.
- For the study region as a whole the value is 564 m; in Condesa, 1,025 m. Condesa's score lies 9.5 points below the study region average (+4.1 for the study region).

## Map

![Care services within 300 m](../../figures/en/care_support.png)

*Map. Care services within 300 m: measured value (m) by manzana across the study region and by lot in Condesa (inset). Dashboard classes; the favourable end is the light end (lower is better).*

## Caveats and open questions

- The sheet's "how to calculate" for this row describes primary healthcare; the care and social support category (SCIAN 623, 624) is used instead, matching the row's name.
