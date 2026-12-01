# Appendix E. Glossary

| Term | Spanish | Definition |
|---|---|---|
| AGEB | AGEB (área geoestadística básica) | INEGI's basic census area; median 36 ha in Mexicali. |
| AMPI | AMPI (índice ajustado de Mazziotta–Pareto) | Composite index method re-scaling each indicator against goalposts and penalising imbalance between components (Mazziotta & Pareto 2018) ([R11](03_recipes.md#r11)). |
| Censoring | Censura | Distances are searched only to the largest band (1,500 m walking); a point with nothing within it has no distance and no access. |
| CFC | CFC | Centro para el Futuro de las Ciudades (Tecnológico de Monterrey); source of the Condesa boundaries, lots and updated manzana geometries. |
| Coefficient of variation | Coeficiente de variación | The spread of a set of scores as a proportion of their mean: 0.1 means the scores typically differ from their mean by a tenth of it ([R12](03_recipes.md#r12)). |
| Core measure | Medida central | The variable sheet's grouping of sub-variables (`group`), for example "Daily essential-services access". |
| DENUE | DENUE | INEGI's National Statistical Directory of Economic Units: establishments with SCIAN activity codes. |
| Domain | Dominio | One of the eight domains of the Adapted Urban Liveability Framework; six are scored. |
| Effective weight | Peso efectivo | An indicator's share of the index's mean level, after domain shares and domain weights ([R12](03_recipes.md#r12)). |
| Fraccionamiento | Fraccionamiento | A subdivision, often gated; Condesa has 40. |
| Goalposts | Metas | The two fixed values, a floor and a target, against which an indicator is scored: the floor scores 0 and the target 100 (the reverse where lower is better). Set in the configuration rather than taken from the study region, they put every area, place and year on one scale; they are provisional until the team confirms them ([R11](03_recipes.md#r11), [R14](03_recipes.md#r14)). |
| GUHVI | GUHVI | Global Urban Heat Vulnerability Index (Turner et al. 2025): exposure, sensitivity and adaptive capability. |
| Heat discomfort | Incomodidad térmica | Daytime felt temperature (UTCI) on a scale that is 0 at 30 °C and 1 at 50 °C, held within that range; it lowers walkability ([R9](03_recipes.md#r9)). |
| Heat weight | Peso del calor | The most that heat can take from a point's walkability rank, 0.5: at 50 °C or hotter a point keeps half its rank (`attenuation` in the configuration) ([R9](03_recipes.md#r9)). |
| IMIP | IMIP | Mexicali's municipal planning institute; source of the facilities layer (public transport stops, police and fire stations), provided via CFC. |
| Index of averages | Índice de los promedios | The index calculated from an area's average indicator scores, as the dashboard's custom weights and a small-area recalculation do; the published score is instead the average of its sample points' indices ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
| Lens | Enfoque | The framework's view of an indicator: quality, proximity, diversity, accessibility or presence. |
| LPUGS | LPUGS (gran espacio verde público urbano) | Large public urban green space: public open space ≥ 1 ha with NDVI ≥ 0.2. |
| LTS | LTS (nivel de estrés del tráfico) | Level of traffic stress for cycling, 1 (all ages) to 4 (most stressful) ([R6](03_recipes.md#r6)). |
| Manzana | Manzana | Census block; median 0.71 ha in Mexicali. |
| Normalised entropy | Entropía normalizada | How evenly the destinations within reach spread across a set's configured sub-types, from 0 (one sub-type or none) to 1 (all equally); the diversity indicators ([R4](03_recipes.md#r4)). |
| Observed range | Rango observado | The gap between an indicator's lowest and highest values over the study region's sample points (`inf` and `sup` in the parameters file) ([R11](03_recipes.md#r11)). |
| Penalty | Penalización | The spread times the coefficient of variation, subtracted from a composite's mean score so that doing well on one component cannot wholly make up for doing badly on another ([R12](03_recipes.md#r12)). |
| Polarity | Polaridad | Whether higher or lower values of an indicator are better ([R11](03_recipes.md#r11)). |
| Rank (percentile rank) | Rango (rango percentil) | The share of sample points with a value no higher than this one's, from just above 0 to 1; walkability is ranked before heat lowers it ([R9](03_recipes.md#r9)). |
| Reference | Referencia | The midpoint of an indicator's goalposts; it scores 50 on the reported scale (100 in the calculation). Until 1 December 2026 it was the study region average ([R11](03_recipes.md#r11)). |
| Sample point | Punto de muestra | A location every 30 m along the pedestrian network (and one per Condesa lot) at which indicators are computed ([R1](03_recipes.md#r1)). |
| SCIAN | SCIAN | Sistema de Clasificación Industrial de América del Norte, the North American Industry Classification System as used in Mexico. |
| Share | Parte | This index's own device, in neither Higgs et al. (2019) nor Mazziotta and Pareto: an indicator counted in several domains counts ½ in each of two, ⅓ in each of three, so that it counts once in all ([R12](03_recipes.md#r12)). |
| Soft threshold | Umbral suave | An S-shaped (logistic) curve turning a distance into an access score: about 1 beside the destination, 0.5 at the threshold, near 0 at twice the threshold ([R10](03_recipes.md#r10)). |
| Spread | Dispersión | The weighted standard deviation of the scores being combined ([R12](03_recipes.md#r12)). |
| Standard deviation | Desviación estándar | How widely values spread around their average: usually about two-thirds of values lie within one standard deviation of it ([R9](03_recipes.md#r9)). |
| Standard score (z-score) | Puntuación estándar (puntuación z) | How many standard deviations a value lies above (+) or below (−) the average of all urban sample points; it puts measures in different units on a common footing ([R9](03_recipes.md#r9)). |
| Steepness | Pendiente | How sharply a soft threshold's score falls around the threshold; 5 throughout (`k` in the configuration) ([R10](03_recipes.md#r10)). |
| Study region | Región de estudio | The Mexicali urban area together with the Condesa development. |
| UTCI | UTCI | Universal Thermal Climate Index (°C): felt temperature from air temperature, radiant temperature, humidity and wind. |
| Weight | Peso | Mazziotta and Pareto's (2022) weight of a component in the weighted mean and standard deviation. It is 1 for every indicator and domain in the published index, which therefore reproduces the unweighted 2019 formula. The dashboard and R15 let users change domain weights ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
