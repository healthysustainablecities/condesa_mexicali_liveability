# Care service diversity within 500 m

[← Back to contents](../README.md)

> Diversity (Shannon entropy, 0-1) of the kinds of care service within a 500 m walk.

## Identity

| | |
|---|---|
| Identifier | `div_care_500m` |
| Core measure (variable sheet) | Health, education and care access |
| Sheet / register ID | – |
| Sample point variable | `sp_walk_diversity_care_500m` |
| Area variable (measured value) | `avg_diversity_walk_care_500m` (0–1) |
| Normalised score | `index_uli__div_care_500m` |
| Domains (share of weight) | [Social infrastructure](domain_social_infrastructure.md) |
| Subdomain | Public services |
| Lens | Diversity |
| Better when | higher |
| Effective weight in the index | `uli` 1.7% · `uli_plain` 1.7% |
| Status | Scored in the published index |

## Rationale and interpretation

*Pending: Not recorded in the project register.*

**How to read it.** Mean diversity of care services within a 500 m walk: … (0 = one kind or none, 1 = every kind equally).

**Diversity of care services** (Health, education and care access; ID –)
- *How to calculate (variable sheet):* ?

## Data sources

**Sources declared in the configuration:**

- INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.

**Source recorded by GHSCI (data dictionary)** (`avg_diversity_walk_care_500m`):

- OpenStreetMap: Geofabrik GmbH, 20260815, ODbL, https://download.geofabrik.de/north-america/mexico-latest.osm.pbf, OpenStreetMap Contributors.  Geofabrik GmbH (2026). https://download.geofabrik.de/north-america/mexico-latest.osm.pbf; INEGI, Directorio Estadistico Nacional de Unidades Economicas (DENUE): 2026-05, Terminos de Libre Uso de la Informacion del INEGI, https://www.inegi.org.mx/app/mapa/denue/, INEGI (2026). Directorio Estadistico Nacional de Unidades Economicas (DENUE), mayo 2026. Instituto Nacional de Estadistica y Geografia, Mexico.

**Destination filter:**

- `denue_care_support` (Care and social support services (DENUE)): `MX/INEGI/DENUE_2026/denue_inegi_02_.shp` — Destination filter: `"codigo_act LIKE '623%' OR codigo_act LIKE '624%'"`

**Inputs:** [Diversity sets and their sub-types](diversity_sets.md), [DENUE destinations by SCIAN code](denue_destinations.md)

## Method: theory

1. For each of the 3 sub-types of the set "care" (`childcare`, `residential_care`, `social_assistance`), the number of distinct destinations reachable within 500 m along the pedestrian network (R4).
2. Each sub-type's proportion is its count divided by the total over all sub-types.
3. Diversity, the normalised Shannon entropy, which measures how evenly what is reachable spreads across the sub-types: `diversity = −sum(proportion × ln proportion) / ln(3)`, from 0 (one sub-type or none) to 1 (every sub-type equally). It divides by the number of sub-types configured (3), not the number present.
4. AMPI normalisation (R11), aggregation (R12) and areas (R13).

## Method: practice

**Recipes:** [R1. Sample points and the pedestrian network](../03_recipes.md#r1), [R4. Diversity of what is reachable](../03_recipes.md#r4), [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14)

**Configuration** ([`MX_Mexicali_2025_ULI.yml:1632`](../../data/MX_Mexicali_2025_ULI.yml#L1632)):

```yaml
- variable: sp_walk_diversity_care_500m
  goalposts: {min: 0, max: 1}
  name: div_care_500m
  domains: [social_infrastructure]
  group: {es: 'Acceso a salud, educación y cuidados', en: 'Health, education and care access'}
  label: {es: 'Diversidad de servicios de cuidado a 500 m', en: 'Care service diversity within 500 m'}
  reading: {es: 'Diversidad media de servicios de cuidado a 500 m a pie: {value} (0 = un tipo o ninguno, 1 = todos los tipos por igual)', en: 'Mean diversity of care services within a 500 m walk: {value} (0 = one kind or none, 1 = every kind equally)'}
  subdomain: {es: 'Servicios públicos', en: 'Public services'}
  about:
    es: Diversidad (entropía de Shannon, 0-1) de los tipos de servicio de cuidado a 500 m a pie.
    en: Diversity (Shannon entropy, 0-1) of the kinds of care service within a 500 m walk.
  sources:
    - 'INEGI (2026) Directorio Estadístico Nacional de Unidades Económicas (DENUE), May 2026.'
```

**Code (GHSCI):**

- [`process/subprocesses/_accessibility_spec.py:1085`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1085) `_banded_counts()`
- [`process/subprocesses/_accessibility_spec.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L615) `normalised_entropy()`
- [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`
- [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

|  | Sample point variable | Transform | Goalposts (scale scored) | observed range | skew / kurt. / tied | Flags |
|---|---|---|---|---|---|---|
| `uli` | sp_walk_diversity_care_500m | as measured | 0.000 · 0.500 · 1.000 | 0.000 – 1.000 | 2.91 / 7.16 / 89.8% | skewed |
| `uli_plain` | sp_walk_diversity_care_500m | as measured | 0.000 · 0.500 · 1.000 | 0.000 – 1.000 | 2.91 / 7.16 / 89.8% | skewed |

*Goalposts: min · reference (their midpoint, which scores 50) · max (R11). Observed range: the lowest and highest values over the sample points (`inf`, `sup`), for comparison. Skewness measures how lopsided the values are (0 when symmetrical); kurtosis, how common extreme values are (0 for a bell curve); and tied, the share of points sharing the most common value. Flags: `skewed` where skewness is above 2 or below −2 and kurtosis above 3.5; `tied` where at least 90% of points share one value. The steepness sets how sharply soft access falls around the threshold (R10).*

## Recalculation (Reimagina Urbano)

A new destination adds 1 to its sub-type's count at points within 500 m along the network; diversity is recomputed at those points.

With the fixed goalposts of the parameters file (`min` and `max`, R14), a new value is held between them and scored `70 + 60 × (value − min) / (max − min)` where higher is better, or `130 − 60 × (value − min) / (max − min)` where lower is better; the domain and index are recomputed by R12 and reported on 0–100 (`(score − 70) / 0.6`). Because the goalposts do not change, a scenario is compared with the baseline on the same scale, and no other area moves.

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region value | 0.09 | 0.00 |
| Region score (`uli`) | +1.7 | −3.6 |
| Areas with a value | 14,216 of 14,252 manzanas | 13,265 of 14,988 lots |
| Median (P25–P75), weighted | 0.00 (0.00 – 0.00) | 0.00 (0.00 – 0.00) |
| Range | 0.00 – 1.00 | 0.00 – 0.00 |
| Score: median (P25–P75) (`uli`) | −3.6 (−3.6 – −3.6) | −3.6 (−3.6 – −3.6) |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- Study region: Mean diversity of care services within a 500 m walk: 0.09 (0 = one kind or none, 1 = every kind equally).
- Condesa: Mean diversity of care services within a 500 m walk: 0.00 (0 = one kind or none, 1 = every kind equally).
- For the study region as a whole the value is 0.09; in Condesa, 0.00. Condesa's score lies 3.6 points below the study region average (+1.7 for the study region).

## Map

![Care service diversity within 500 m](../../figures/en/div_care_500m.png)

*Map. Care service diversity within 500 m: measured value (0–1) by manzana across the study region and by lot in Condesa (inset). Dashboard classes; the favourable end is the light end (higher is better).*

## Caveats and open questions

- The sheet's method for this row was not specified ("?"); the sub-types are the SCIAN groups within care and social support (configuration).
