# Índice de entornos vivibles para Mexicali: Caminabilidad (300 m), sin atenuación por confort térmico

[← Volver al contenido](../README.md)

> Promedio de las puntuaciones de los dominios del Índice de entornos vivibles para Mexicali, cada una resumen de sus subindicadores normalizados, menos una penalización por la variación entre dominios que premia un desempeño equilibrado. Se expresa en puntos por encima o por debajo del promedio de la región de estudio (0).

El Índice de entornos vivibles se basa en el Índice ajustado de Mazziotta-Pareto (AMPI): cada subindicador se reescala de modo que 0 es el promedio de la región de estudio (su media en todos los puntos de muestra), y las puntuaciones son puntos por encima o por debajo de él. Cada dominio es la media ponderada de sus subindicadores menos una penalización por el desequilibrio entre ellos, y el índice es, del mismo modo, la media de los dominios menos una penalización por el desequilibrio entre dominios. Un subindicador que atañe a varios dominios cuenta en cada uno con una parte igual de su peso (un tercio en cada uno de tres), de modo que en total no pesa más que uno de un solo dominio. Se calcula en puntos de muestra a lo largo de la red peatonal, se promedia a las celdas de la cuadrícula y, ponderado por población, a áreas mayores.

Variante del índice en la que la caminabilidad no se atenúa por confort térmico (`sp_walk_idx_300`) y el confort térmico diurno (`sp_utci_day_mean`) se puntúa como indicador del entorno medioambiental, de modo que el confort térmico cuenta exactamente una vez. Se puntúa contra sus propias metas.

## Dominios

| Dominios | n | Puntuación de la región: Región de estudio (Mexicali con Condesa) | Condesa |
|---|---|---|---|
| [Entorno medioambiental](domain_ambient_environment.md) | 9 | −1.8 | +1.0 |
| [Ambiente construido](domain_built_environment.md) | 8 | +1.5 | −16.5 |
| [Desarrollo económico](domain_economic_development.md) | 6 | +1.9 | −14.8 |
| [Vivienda](domain_housing.md) | – | – | – |
| [Movilidad y transporte](domain_mobility_transport.md) | 10 | +2.0 | −14.4 |
| [Seguridad y protección](domain_safety.md) | 5 | +2.2 | −20.7 |
| [Infraestructura social](domain_social_infrastructure.md) | 13 | +2.3 | −11.6 |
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

**Configuración:** [`MX_Mexicali_2025_ULI.yml:1019`](../../data/MX_Mexicali_2025_ULI.yml#L1019); [`MX_Mexicali_2025_ULI_composite_uli_plain_parameters.yml`](../../data/MX_Mexicali_2025_ULI_composite_uli_plain_parameters.yml)

**Código (GHSCI):** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2256`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2256) `propagate()`

## Recálculo (Reimagina Urbano)

Con las metas fijas del archivo de parámetros (`min` y `max`, R14), un nuevo valor se mantiene entre ellas y se puntúa `70 + 60 × (valor − mín) / (máx − mín)` donde mayor es mejor, o `130 − 60 × (valor − mín) / (máx − mín)` donde menor es mejor; el dominio y el índice se recalculan con R12 y se reportan de 0 a 100 (`(puntuación − 70) / 0.6`). Como las metas no cambian, un escenario se compara con la línea base en la misma escala, y ninguna otra área se mueve.

Una herramienta que recalcula manzanas o lotes con pesos elegidos por el usuario puntúa cada área a partir de sus promedios, con las mismas metas fijas (R15). Los pesos se aplican solo a los seis dominios, la fórmula no cambia, y R15 incluye un ejemplo resuelto, una implementación de referencia y valores de prueba.

[R14. Metas fijas y recálculo de un escenario](../03_recipes.md#r14) · [R15. Recálculo de áreas pequeñas con pesos del usuario](../03_recipes.md#r15)

## Resultados

| Medida | Región de estudio (Mexicali con Condesa) | Condesa |
|---|---|---|
| Puntuación de la región (`uli_plain`) | +1.0 | −13.5 |
| Puntuación de la región (`uli_plain_mean`) | +1.3 | −12.6 |
| Puntuación de la región (`uli_plain_penalty`) | 0.36 | 0.86 |
| Áreas con valor | 14,145 de 14,252 manzanas | 12,186 de 14,988 lotes |
| Mediana (P25–P75), ponderada | +0.8 (−3.1 – +4.1) | −12.3 (−17.5 – −10.7) |
| Rango | −20.1 – +14.3 | −20.5 – −3.3 |

*Distribuciones: manzanas de la región de estudio ponderadas por su población censal (2020); lotes de Condesa con igual peso (3.2 residentes supuestos por lote). Los valores de la región son los que GHSCI reporta para cada región en conjunto.*

- La región de estudio (Mexicali con Condesa) puntúa +1.0, y Condesa −13.5: 13.5 puntos por debajo del promedio de la región de estudio. La penalización mide el desequilibrio entre dominios (`_penalty`, sin centrar).

## Mapa

![Índice de entornos vivibles para Mexicali: Caminabilidad (300 m), sin atenuación por confort térmico](../../figures/es/uli_plain.png)

*Mapa. Índice de entornos vivibles para Mexicali: Caminabilidad (300 m), sin atenuación por confort térmico: puntuación por manzana en la región de estudio y por lote en Condesa (recuadro), en puntos respecto al promedio de la región de estudio (0); azul es mejor.*

## Advertencias y pendientes

- El índice es provisional: los indicadores de cada dominio y la forma de calcularlo siguen en revisión.
