# Food within 1.5 km by low-stress cycling

[← Back to contents](../README.md)

> Distance to the nearest fresh food or convenience store using only low-stress cycling streets (LTS 1-2), scored with a 1.5 km soft threshold.

## Identity

| | |
|---|---|
| Identifier | `cycle_low_stress_food` |
| Core measure (variable sheet) | Level of traffic stress for cycling |
| Sheet / register ID | #62 |
| Sample point variable | `sp_cycle_safe_nearest_node_fresh_food_pooled` |
| Area variable (measured value) | `avg_cycle_dist_safe_fresh_food_pooled` (m) |
| Normalised score | `index_uli__cycle_low_stress_food` |
| Domains (share of weight) | [Safety and protection](domain_safety.md) (33%), [Mobility and transport](domain_mobility_transport.md) (33%), [Built environment](domain_built_environment.md) (33%) |
| Subdomain | Safety and protection: Road safety; Mobility and transport: Active mobility; Built environment: Urban design |
| Lens | Proximity |
| Better when | measured value lower (transformed score higher) |
| Effective weight in the index | `uli` 6.2% · `uli_plain` 6.2% |
| Status | Scored in the published index |

## Rationale and interpretation

> Designing side alleys to promote walking and cycling integrates residents into the urban fabric and supports a healthy, human-oriented environment.
>
> — *Indicator register #62: Level of cycling traffic stress (Mobility & Transport / Active Travel)*

- Workbook citation: Skalicky & Čerpes, 2019, 'Comprehensive assessment methodology for liveable residential environment'
- Article list: #23: Sarkar (2020), ‘Socio-physical liveability through socio-spatiality in low-income resettlement archetypes - A case of slum rehabilitation housing in Mumbai, India.’
- ⚠ the workbook citation names no author of the listed article; verify before citing (citation_audit.csv)

**How to read it.** On average the nearest fresh food or convenience store is … away by low-stress streets (lower is better).

**Average distance to nearest** (Level of Traffic Stress for Cycling; ID –)
- *How to calculate (variable sheet):* USE GHSCI CALCULATION HERE
- *Doubts (sheet):* This is a suite of variables that we need to disaggregate.

## Data sources

**Sources declared in the configuration:**

- OpenStreetMap contributors (Geofabrik Mexico extract, 15 August 2026); level of traffic stress classified by GHSCI.
- INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.

**Source recorded by GHSCI (data dictionary)** (`avg_cycle_dist_safe_fresh_food_pooled`):

- OpenStreetMap: Geofabrik GmbH, 20260815, ODbL, https://download.geofabrik.de/north-america/mexico-latest.osm.pbf, OpenStreetMap Contributors.  Geofabrik GmbH (2026). https://download.geofabrik.de/north-america/mexico-latest.osm.pbf

**Inputs:** [Cycling network by level of traffic stress (LTS)](lts_network.md)

## Method: theory

1. Cycling network classified by level of traffic stress (LTS 1–4) and restricted to low-stress links (LTS 1 or 2) where cycling or walking the bike is permitted (R6).
2. Distance along that network to the nearest destination (R2), searched to 5,000 m.
3. Soft access (R10), with threshold = 1,500 m and steepness = 5; a point with no value scores 0. Then R11–R13.

## Method: practice

**Recipes:** [R1. Sample points and the pedestrian network](../03_recipes.md#r1), [R6. Level of traffic stress and the low-stress cycling network](../03_recipes.md#r6), [R2. Network distance to the nearest destination, censored](../03_recipes.md#r2), [R10. Transforms: soft thresholds and stepped ladders](../03_recipes.md#r10), [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14)

**Configuration** ([`MX_Mexicali_2025_ULI.yml:1459`](../../data/MX_Mexicali_2025_ULI.yml#L1459)):

```yaml
- variable: sp_cycle_safe_nearest_node_fresh_food_pooled
  goalposts: {min: 0, max: 1}
  name: cycle_low_stress_food
  domains: [safety, mobility_transport, built_environment]
  transform: {soft_threshold: 1500}
  group: {es: 'Nivel de estrés del tráfico para ciclismo', en: 'Level of traffic stress for cycling'}
  label: {es: 'Alimentos a menos de 1.5 km en bicicleta de bajo estrés', en: 'Food within 1.5 km by low-stress cycling'}
  reading: {es: 'En promedio, la tienda de alimentos más cercana está a {value} por calles de bajo estrés', en: 'On average the nearest fresh food or convenience store is {value} away by low-stress streets'}
  subdomain:
    safety: {es: 'Seguridad vial', en: 'Road safety'}
    mobility_transport: {es: 'Movilidad activa', en: 'Active mobility'}
    built_environment: {es: 'Diseño urbano', en: 'Urban design'}
  about:
    es: Distancia a la tienda de alimentos frescos o de conveniencia más cercana usando solo calles de bajo estrés para bicicleta (LTS 1-2), puntuada con un umbral suave de 1.5 km.
    en: Distance to the nearest fresh food or convenience store using only low-stress cycling streets (LTS 1-2), scored with a 1.5 km soft threshold.
  sources:
    - 'OpenStreetMap contributors (Geofabrik Mexico extract, 15 August 2026); level of traffic stress classified by GHSCI.'
    - 'INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.'
```

**Code (GHSCI):**

- [`process/subprocesses/_cycling_lts_network.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_lts_network.py#L615) `assign_lts()`
- [`process/subprocesses/_cycling_accessibility.py:461`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_accessibility.py#L461) `cycling_poi_distance()`
- [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`
- [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`
- [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

|  | Sample point variable | Transform | Goalposts (scale scored) | observed range | skew / kurt. / tied | Flags |
|---|---|---|---|---|---|---|
| `uli` | sp_cycle_safe_nearest_node_fresh_food_pooled | soft access, 1,500 m threshold, steepness 5 | 0.000 · 0.500 · 1.000 | 0.000 – 0.993 | −0.34 / −1.76 / 28.6% | none |
| `uli_plain` | sp_cycle_safe_nearest_node_fresh_food_pooled | soft access, 1,500 m threshold, steepness 5 | 0.000 · 0.500 · 1.000 | 0.000 – 0.993 | −0.34 / −1.76 / 28.6% | none |

*Goalposts: min · reference (their midpoint, which scores 50) · max (R11). Observed range: the lowest and highest values over the sample points (`inf`, `sup`), for comparison. Skewness measures how lopsided the values are (0 when symmetrical); kurtosis, how common extreme values are (0 for a bell curve); and tied, the share of points sharing the most common value. Flags: `skewed` where skewness is above 2 or below −2 and kurtosis above 3.5; `tied` where at least 90% of points share one value. The steepness sets how sharply soft access falls around the threshold (R10).*

## Recalculation (Reimagina Urbano)

Reclassifying a link's LTS (for example, a new protected cycle lane) changes the low-stress subnetwork; distances must be recomputed for points connected through that link.

With the fixed goalposts of the parameters file (`min` and `max`, R14), a new value is held between them and scored `70 + 60 × (value − min) / (max − min)` where higher is better, or `130 − 60 × (value − min) / (max − min)` where lower is better; the domain and index are recomputed by R12 and reported on 0–100 (`(score − 70) / 0.6`). Because the goalposts do not change, a scenario is compared with the baseline on the same scale, and no other area moves.

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region value | 826 m | 1,025 m |
| Region score (`uli`) | +10.4 | −27.9 |
| Areas with a value | 12,510 of 14,252 manzanas | 1,530 of 14,988 lots |
| Median (P25–P75), weighted | 677 m (418 m – 1,062 m) | 550 m (402 m – 743 m) |
| Range | 10 m – 5,552 m | 57 m – 5,142 m |
| Nothing within the distance searched | 9.3% | 88.5% |
| Score: median (P25–P75) (`uli`) | +20.5 (−2.4 – +24.7) | −33.5 (−33.5 – −33.5) |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

*A mean distance is taken over the sample points that found a destination within the distance searched; the row "Nothing within the distance searched" gives the share of population in areas that found none.*

- Study region: On average the nearest fresh food or convenience store is 826 m away by low-stress streets.
- Condesa: On average the nearest fresh food or convenience store is 1,025 m away by low-stress streets.
- For the study region as a whole the value is 826 m; in Condesa, 1,025 m. Condesa's score lies 27.9 points below the study region average (+10.4 for the study region).

## Map

![Food within 1.5 km by low-stress cycling](../../figures/en/cycle_low_stress_food.png)

*Map. Food within 1.5 km by low-stress cycling: measured value (m) by manzana across the study region and by lot in Condesa (inset). Dashboard classes; the favourable end is the light end (lower is better).*

## Caveats and open questions

- The sheet describes level of traffic stress as a suite of variables still to be disaggregated; the destination (fresh food or convenience, from OpenStreetMap) and the 1.5 km threshold are a provisional single choice from that suite.
