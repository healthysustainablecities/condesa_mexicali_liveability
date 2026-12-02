# Índice de entornos vivibles para Mexicali

[← Volver al contenido](../README.md)

> Promedio de las puntuaciones de los dominios del Índice de entornos vivibles para Mexicali, cada una resumen de sus subindicadores puntuados de 0 (un piso) a 100 (una meta), menos una penalización por la variación entre dominios que premia un desempeño equilibrado. En una escala de 0 a 100.

El Índice de entornos vivibles se basa en el Índice ajustado de Mazziotta-Pareto (AMPI): cada subindicador se puntúa entre metas fijas, de 0 en un piso (por ejemplo, ninguna escuela al alcance) a 100 en una meta (una a la puerta), de modo que las puntuaciones comparten una escala y no dependen del promedio de la región de estudio. Cada dominio es la media ponderada de sus subindicadores menos una penalización por el desequilibrio entre ellos, y el índice es, del mismo modo, la media de los dominios menos una penalización por el desequilibrio entre dominios. Un subindicador que atañe a varios dominios cuenta en cada uno con una parte igual de su peso (un tercio en cada uno de tres), de modo que en total no pesa más que uno de un solo dominio. Se calcula en puntos de muestra a lo largo de la red peatonal, se promedia a las celdas de la cuadrícula y, ponderado por población, a áreas mayores. Las metas son provisionales (diciembre de 2026); la caminabilidad y los subíndices de vulnerabilidad al calor siguen siendo relativos a la ciudad por construcción.

Índice publicado: la caminabilidad entra atenuada por el confort térmico diurno (`sp_walk_idx_300_tm`), y el confort térmico no se puntúa por separado. Véase también la variante [Índice de entornos vivibles para Mexicali: Caminabilidad (300 m), sin atenuación por confort térmico](uli_plain.md).

## Dominios

| Dominios | n | Puntuación de la región: Región de estudio (Mexicali con Condesa) | Condesa |
|---|---|---|---|
| [Entorno medioambiental](domain_ambient_environment.md) | 8 | 30.4 | 37.3 |
| [Ambiente construido](domain_built_environment.md) | 8 | 39.3 | 10.7 |
| [Desarrollo económico](domain_economic_development.md) | 6 | 56.7 | 29.1 |
| [Vivienda](domain_housing.md) | – | – | – |
| [Movilidad y transporte](domain_mobility_transport.md) | 10 | 42.6 | 15.1 |
| [Seguridad y protección](domain_safety.md) | 5 | 63.9 | 28.5 |
| [Infraestructura social](domain_social_infrastructure.md) | 13 | 27.2 | 3.9 |
| [Características sociodemográficas](domain_sociodemographics.md) | – | – | – |

## Método: teoría

```python
# Cada indicador se mantiene dentro de sus metas fijas y se puntúa de 70 en la meta baja a 130 en la alta, invertido donde menor es mejor (R11).
valor = min(max(valor, meta_baja), meta_alta)
puntuación = 70 + 60 * (valor - meta_baja) / (meta_alta - meta_baja)

# Cada dominio combina sus indicadores por la fórmula de Mazziotta–Pareto, cada uno según su peso (1) por su parte (R12).
puntuación_dominio = mazziotta_pareto(puntuaciones_de_sus_indicadores, peso_por_parte)

# El índice combina igual los seis dominios puntuados, cada uno con peso 1 (R12).
puntuación_índice = mazziotta_pareto(puntuaciones_de_dominio, pesos_de_dominio)

# Se reporta de 0 a 100: 70 pasa a ser 0, y 130, 100 (R12).
puntuación_reportada = (puntuación_índice - 70) / 0.6
```

`mazziotta_pareto()` es la puntuación media menos una penalización que crece con la desigualdad de las puntuaciones: dispersión × coeficiente de variación, es decir, la desviación estándar ponderada multiplicada por esa misma desviación como proporción de la media (R12).

Todos los pesos valen 1: el índice publicado no está ponderado, como el de Higgs et al. (2019). La *parte* (`share`) es un recurso propio de este índice, no de Mazziotta y Pareto: un indicador que cuenta en varios dominios cuenta ½ en cada uno de dos, ⅓ en cada uno de tres, de modo que cuenta una sola vez en total. Por eso un indicador de un dominio con pocos miembros pesa más en el índice (1.7% a 6.2%, el peso efectivo). Los pesos personalizados del tablero se describen en R12; el recálculo de áreas pequeñas con pesos del usuario, para Reimagina Urbano, en R15.

**Recetas:** [R10. Transformaciones: umbrales suaves y escalas escalonadas](../03_recipes.md#r10), [R11. Normalización: metas fijas (el Índice Ajustado de Mazziotta–Pareto)](../03_recipes.md#r11), [R12. Agregación: dominios, indicadores compartidos e índice](../03_recipes.md#r12), [R13. De los puntos de muestra a las áreas](../03_recipes.md#r13), [R14. Metas fijas y recálculo de un escenario](../03_recipes.md#r14), [R15. Recálculo de áreas pequeñas con pesos del usuario](../03_recipes.md#r15)

## Método: práctica

**Configuración:** [`MX_Mexicali_2025_ULI.yml:1019`](../../data/MX_Mexicali_2025_ULI.yml#L1019); [`MX_Mexicali_2025_ULI_composite_uli_parameters.yml`](../../data/MX_Mexicali_2025_ULI_composite_uli_parameters.yml)

**Código (GHSCI):** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2256`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2256) `propagate()`

## Recálculo (Reimagina Urbano)

Con las metas fijas del archivo de parámetros (`min` y `max`, R14), un nuevo valor se mantiene entre ellas y se puntúa `70 + 60 × (valor − mín) / (máx − mín)` donde mayor es mejor, o `130 − 60 × (valor − mín) / (máx − mín)` donde menor es mejor; el dominio y el índice se recalculan con R12 y se reportan de 0 a 100 (`(puntuación − 70) / 0.6`). Como las metas no cambian, un escenario se compara con la línea base en la misma escala, y ninguna otra área se mueve.

Una herramienta que recalcula manzanas o lotes con pesos elegidos por el usuario puntúa cada área a partir de sus promedios, con las mismas metas fijas (R15). Los pesos se aplican solo a los seis dominios, la fórmula no cambia, y R15 incluye un ejemplo resuelto, una implementación de referencia y valores de prueba.

[R14. Metas fijas y recálculo de un escenario](../03_recipes.md#r14) · [R15. Recálculo de áreas pequeñas con pesos del usuario](../03_recipes.md#r15)

## Resultados

| Medida | Región de estudio (Mexicali con Condesa) | Condesa |
|---|---|---|
| Puntuación de la región (`uli`) | 41.4 | 19.7 |
| Puntuación de la región (`uli_mean`) | 43.3 | 21.1 |
| Puntuación de la región (`uli_penalty`) | 1.96 | 1.39 |
| Áreas con valor | 14,145 de 14,252 manzanas | 12,186 de 14,988 lotes |
| Mediana (P25–P75), ponderada | 40.9 (34.4 – 46.4) | 20.6 (14.6 – 23.3) |
| Rango | 11.2 – 68.3 | 7.6 – 35.6 |

*Distribuciones: manzanas de la región de estudio ponderadas por su población censal (2020); lotes de Condesa con igual peso (3.2 residentes supuestos por lote). Los valores de la región son los que GHSCI reporta para cada región en conjunto.*

- En la escala de 0 a 100, la región de estudio (Mexicali con Condesa) puntúa 41.4 y Condesa 19.7. Cada indicador se puntúa entre metas fijas y provisionales, de 0 en un piso a 100 en una meta (R11). La penalización mide el desequilibrio entre dominios (`_penalty`), en puntos de la misma escala.

## Mapa

![Índice de entornos vivibles para Mexicali](../../figures/es/uli.png)

*Mapa. Índice de entornos vivibles para Mexicali: puntuación por manzana en la región de estudio y por lote en Condesa (recuadro), de 0 (un piso) a 100 (una meta), contra metas fijas y provisionales; más alto es mejor.*

## Fuentes declaradas en la configuración

- Mazziotta, M. & Pareto, A. (2018) Measuring well-being over time: the Adjusted Mazziotta-Pareto Index versus other non-compensatory indices. Social Indicators Research 136, 967-976.
- Mazziotta, M. & Pareto, A. (2022) Weighted composite indices: the case of the Mazziotta-Pareto Index. Rivista Italiana di Economia Demografia e Statistica 76(4), 17-26.
- Higgs, C. et al. (2019) The Urban Liveability Index: developing a policy-relevant urban liveability composite measure and evaluating associations with transport mode choice. International Journal of Health Geographics 18, 14.
- OECD & JRC (2008) Handbook on Constructing Composite Indicators: Methodology and User Guide. OECD Publishing, Paris.
- Population: GHS-POP R2023A (JRC) and INEGI Censo 2020; Condesa lots at an assumed 3.2 residents each.

## Advertencias y pendientes

- El índice es provisional: los indicadores de cada dominio y la forma de calcularlo siguen en revisión.
