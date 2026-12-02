# Proximity to major roads

[← Back to contents](../README.md)

> Length of major roads within 300 m, a proxy for exposure to traffic noise, pollution and danger; lower is better.

## Identity

| | |
|---|---|
| Identifier | `major_roads` |
| Core measure (variable sheet) | Proximity to high levels of traffic |
| Sheet / register ID | 125 · #125 |
| Sample point variable | `sp_ext_major_road_length_300m` |
| Area variable (measured value) | `ext_major_road_length_300m` (m) |
| Normalised score | `index_uli__major_roads` |
| Domains (share of weight) | [Ambient environment](domain_ambient_environment.md) (50%), [Safety and protection](domain_safety.md) (50%) |
| Subdomain | Ambient environment: Ambient; Safety and protection: Road safety |
| Lens | Proximity |
| Better when | lower |
| Effective weight in the index | `uli` 5.9% · `uli_plain` 5.7% |
| Status | Scored in the published index |

## Rationale and interpretation

> Major roads are a source of air and noise pollution associated with negative health impacts
>
> — *Indicator register #125: Access to major road (Built Environment / Urban Morphology)*

- Workbook citation: Zhan et al., 2018, 'Assessment and Determinants of Satisfaction with Urban Livability in China'; Tao et al., 2015, 'Housing Choices of Migrant Workers in China: Beyond the Hukou Perspective'
- Article list: #18: Jodder (2024), ‘Urban Livability in a Rapidly Urbanizing Mid-Size City: Lessons for Planning in the Global South’
- ⚠ the workbook citation names no author of the listed article; verify before citing (citation_audit.csv)

**How to read it.** On average, … of major roads within 300 m (lower is better).

**Proximity to major roads** (Proximity to high levels of traffic; ID 125)
- *How to calculate (variable sheet):* Length of major roads within a 500m radius of each block/ageb

## Data sources

**Sources declared in the configuration:**

- Mexicali ULI work packages (final_indicators.gpkg, 22 September 2026).

**Source recorded by GHSCI (data dictionary)** (`ext_major_road_length_300m`):

- Work package indicators: Mexicali ULI work packages (final_indicators.gpkg; see excel_work_sheet_key.xlsx)

**Inputs:** [Work package indicators (linked)](work_package_layers.md)

## Method: theory

1. A value prepared outside GHSCI by a work package and linked to the reference areas (R7: by geometry against the reference areas).
2. Replicated to each sample point from the area containing it (`grid`, `condesa_lotes (15 m)`, `manzanas (30 m)`).
3. AMPI normalisation (R11) of the value as measured, aggregation (R12) and areas (R13).

## Method: practice

**Recipes:** [R1. Sample points and the pedestrian network](../03_recipes.md#r1), [R7. Linking externally prepared indicators](../03_recipes.md#r7), [R11. Normalisation: fixed goalposts (the Adjusted Mazziotta–Pareto Index)](../03_recipes.md#r11), [R12. Aggregation: domains, shared indicators and the index](../03_recipes.md#r12), [R13. From sample points to areas](../03_recipes.md#r13), [R14. Fixed goalposts and recalculating a scenario](../03_recipes.md#r14)

**Configuration** ([`MX_Mexicali_2025_ULI.yml:1360`](../../data/MX_Mexicali_2025_ULI.yml#L1360)):

```yaml
- variable: sp_ext_major_road_length_300m
  goalposts: {min: 0, max: 4000}  # judgement, metres: 4 km is about the 95th percentile
  name: major_roads
  domains: [ambient_environment, safety]
  polarity: negative
  lens: proximity
  group: {es: 'Proximidad a altos niveles de tráfico', en: 'Proximity to high levels of traffic'}
  label: {es: 'Proximidad a vialidades principales', en: 'Proximity to major roads'}
  reading: {es: 'En promedio, {value} de vialidades principales a 300 m', en: 'On average, {value} of major roads within 300 m'}
  subdomain:
    ambient_environment: {es: 'Medioambiente', en: 'Ambient'}
    safety: {es: 'Seguridad vial', en: 'Road safety'}
  about:
    es: Longitud de vialidades principales a 300 m, una aproximación a la exposición al ruido, la contaminación y el riesgo del tráfico; menor es mejor.
    en: Length of major roads within 300 m, a proxy for exposure to traffic noise, pollution and danger; lower is better.
  sources:
    - 'Mexicali ULI work packages (final_indicators.gpkg, 22 September 2026).'
```

**Code (GHSCI):**

- [`process/subprocesses/_linkage_indicators.py:403`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L403) `match_by_geometry()`
- [`process/subprocesses/_linkage_indicators.py:537`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L537) `sample_point_values()`
- [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`
- [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

|  | Sample point variable | Transform | Goalposts (scale scored) | observed range | skew / kurt. / tied | Flags |
|---|---|---|---|---|---|---|
| `uli` | sp_ext_major_road_length_300m | as measured | 0 · 2,000 · 4,000 | 0 – 8,368 | 0.62 / 0.16 / 20.7% | none |
| `uli_plain` | sp_ext_major_road_length_300m | as measured | 0 · 2,000 · 4,000 | 0 – 8,368 | 0.62 / 0.16 / 20.7% | none |

*Goalposts: min · reference (their midpoint, which scores 50) · max (R11). Observed range: the lowest and highest values over the sample points (`inf`, `sup`), for comparison. Skewness measures how lopsided the values are (0 when symmetrical); kurtosis, how common extreme values are (0 for a bell curve); and tied, the share of points sharing the most common value. Flags: `skewed` where skewness is above 2 or below −2 and kurtosis above 3.5; `tied` where at least 90% of points share one value. The steepness sets how sharply soft access falls around the threshold (R10).*

## Recalculation (Reimagina Urbano)

The value comes from an external work package: a scenario (for example, more vegetation) replaces the area's value, which is replicated to its sample points.

With the fixed goalposts of the parameters file (`min` and `max`, R14), a new value is held between them and scored `70 + 60 × (value − min) / (max − min)` where higher is better, or `130 − 60 × (value − min) / (max − min)` where lower is better; the domain and index are recomputed by R12 and reported on 0–100 (`(score − 70) / 0.6`). Because the goalposts do not change, a scenario is compared with the baseline on the same scale, and no other area moves.

## Results

| Measure | Study region (Mexicali incl. Condesa) | Condesa |
|---|---|---|
| Region value | 1,996 m | 414 m |
| Region score (`uli`) | 51.4 | 85.7 |
| Areas with a value | 14,200 of 14,252 manzanas | 13,265 of 14,988 lots |
| Median (P25–P75), weighted | 1,848 m (1,075 m – 2,890 m) | 0 m (0 m – 949 m) |
| Range | 0 m – 16,859 m | 0 m – 2,115 m |
| Score: median (P25–P75) (`uli`) | 57.5 (33.3 – 75.4) | 100.0 (66.7 – 100.0) |

*Distributions: study region manzanas weighted by census population (2020); Condesa lots weighted equally (3.2 residents assumed per lot). Region values are those GHSCI reports for each region as a whole.*

- Study region: On average, 1,996 m of major roads within 300 m.
- Condesa: On average, 414 m of major roads within 300 m.
- For the study region as a whole the value is 1,996 m; in Condesa, 414 m. On the index's 0–100 scale, the indicator scores 51.4 for the study region and 85.7 for Condesa.

## Map

![Proximity to major roads](../../figures/en/major_roads.png)

*Map. Proximity to major roads: measured value (m) by manzana across the study region and by lot in Condesa (inset). Dashboard classes; the favourable end is the light end (lower is better).*

## Caveats and open questions

- The sheet describes major road length within 500 m; the delivered variable is within 300 m (final_indicators.gpkg).
