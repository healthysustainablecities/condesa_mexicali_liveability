# Tamaño de manzana (perímetro)

[← Volver al contenido](../README.md)

> Perímetro medio de manzana (m); las manzanas más pequeñas son más caminables; menor es mejor.

## Identificación

| | |
|---|---|
| Identificador | `block_size` |
| Medida central (hoja de variables) | Presencia de infraestructura peatonal |
| ID de la hoja / registro | – |
| Variable en puntos de muestra | `sp_ext_block_perimeter_m` |
| Variable de área (valor medido) | `ext_block_perimeter_m` (m) |
| Puntuación normalizada | `index_uli__block_size` |
| Dominios (parte del peso) | [Ambiente construido](domain_built_environment.md) (33%), [Movilidad y transporte](domain_mobility_transport.md) (33%), [Seguridad y protección](domain_safety.md) (33%) |
| Subdominio | Ambiente construido: Morfología urbana; Movilidad y transporte: Movilidad activa; Seguridad y protección: Seguridad vial |
| Enfoque | Presencia |
| Mejor si es | menor |
| Peso efectivo en el índice | `uli` 6.2% · `uli_plain` 6.2% |
| Estado | Se puntúa en el índice publicado |

## Justificación e interpretación

*Pendiente: No consta en el registro del proyecto.*

**Cómo leerlo.** Las manzanas miden en promedio … de perímetro (menor es mejor).

**Block size** (Pedestrian infrastructure presence; ID –) (en inglés en la hoja)
- *Cómo calcular (hoja de variables):* Average block length/perimeter
- *Notas (hoja):* Smaller blocks are generally more walkable.
- *Dudas (hoja):* This one is very important if we consider that Condesa is comprised of multiple gated communities

## Fuentes de datos

**Fuentes declaradas en la configuración:**

- Mexicali ULI work packages (final_indicators.gpkg, 22 September 2026).

**Fuente registrada por GHSCI (diccionario de datos)** (`ext_block_perimeter_m`):

- Work package indicators: Mexicali ULI work packages (final_indicators.gpkg; see excel_work_sheet_key.xlsx)

**Insumos:** [Indicadores de los paquetes de trabajo (vinculados)](work_package_layers.md)

## Método: teoría

1. Valor preparado fuera de GHSCI por un paquete de trabajo y vinculado a las áreas de referencia (R7: por geometría contra las áreas de referencia).
2. Replicado a cada punto de muestra desde el área que lo contiene (`grid`, `condesa_lotes (15 m)`, `manzanas (30 m)`).
3. Normalización AMPI (R11) del valor tal cual, agregación (R12) y áreas (R13).

## Método: práctica

**Recetas:** [R1. Puntos de muestra y red peatonal](../03_recipes.md#r1), [R7. Vinculación de indicadores preparados externamente](../03_recipes.md#r7), [R11. Normalización: metas fijas (el Índice Ajustado de Mazziotta–Pareto)](../03_recipes.md#r11), [R12. Agregación: dominios, indicadores compartidos e índice](../03_recipes.md#r12), [R13. De los puntos de muestra a las áreas](../03_recipes.md#r13), [R14. Metas fijas y recálculo de un escenario](../03_recipes.md#r14)

**Configuración** ([`MX_Mexicali_2025_ULI.yml:1406`](../../data/MX_Mexicali_2025_ULI.yml#L1406)):

```yaml
- variable: sp_ext_block_perimeter_m
  goalposts: {min: 400, max: 2000}  # judgement, metres: a 100 m block to a superblock
  name: block_size
  domains: [built_environment, mobility_transport, safety]
  polarity: negative
  lens: presence
  group: {es: 'Presencia de infraestructura peatonal', en: 'Pedestrian infrastructure presence'}
  label: {es: 'Tamaño de manzana (perímetro)', en: 'Block size (perimeter)'}
  reading: {es: 'Las manzanas miden en promedio {value} de perímetro', en: 'Blocks average {value} in perimeter'}
  subdomain:
    built_environment: {es: 'Morfología urbana', en: 'Urban morphology'}
    mobility_transport: {es: 'Movilidad activa', en: 'Active mobility'}
    safety: {es: 'Seguridad vial', en: 'Road safety'}
  about:
    es: Perímetro medio de manzana (m); las manzanas más pequeñas son más caminables; menor es mejor.
    en: Mean block perimeter (m); smaller blocks are more walkable; lower is better.
  sources:
    - 'Mexicali ULI work packages (final_indicators.gpkg, 22 September 2026).'
```

**Código (GHSCI):**

- [`process/subprocesses/_linkage_indicators.py:403`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L403) `match_by_geometry()`
- [`process/subprocesses/_linkage_indicators.py:537`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L537) `sample_point_values()`
- [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`
- [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`

|  | Variable en puntos de muestra | Transformación | Metas (escala puntuada) | rango observado | asim. / curt. / empates | Alertas |
|---|---|---|---|---|---|---|
| `uli` | sp_ext_block_perimeter_m | tal cual | 400 · 1,200 · 2,000 | 101 – 9,533 | 3.67 / 20.36 / 0.2% | skewed |
| `uli_plain` | sp_ext_block_perimeter_m | tal cual | 400 · 1,200 · 2,000 | 101 – 9,533 | 3.67 / 20.36 / 0.2% | skewed |

*Metas: mín. · referencia (su punto medio, que puntúa 50) · máx. (R11). Rango observado: los valores más bajo y más alto en los puntos de muestra (`inf`, `sup`), como comparación. La asimetría (*skewness*) mide qué tan cargados hacia un lado están los valores (0 si son simétricos); la curtosis (*kurtosis*), qué tan frecuentes son los valores extremos (0 para una curva de campana); y los empates, la parte de los puntos que comparten el valor más común. Alertas: `skewed` cuando la asimetría es mayor que 2 o menor que −2 y la curtosis de 3.5; `tied` cuando al menos 90% de los puntos comparten un valor. La pendiente fija qué tan bruscamente cae el acceso suave alrededor del umbral (R10).*

## Recálculo (Reimagina Urbano)

El valor viene de un paquete de trabajo externo: un escenario (p. ej., más vegetación) sustituye el valor del área y se replica a sus puntos de muestra.

Con las metas fijas del archivo de parámetros (`min` y `max`, R14), un nuevo valor se mantiene entre ellas y se puntúa `70 + 60 × (valor − mín) / (máx − mín)` donde mayor es mejor, o `130 − 60 × (valor − mín) / (máx − mín)` donde menor es mejor; el dominio y el índice se recalculan con R12 y se reportan de 0 a 100 (`(puntuación − 70) / 0.6`). Como las metas no cambian, un escenario se compara con la línea base en la misma escala, y ninguna otra área se mueve.

## Resultados

| Medida | Región de estudio (Mexicali con Condesa) | Condesa |
|---|---|---|
| Valor de la región | 677 m | 712 m |
| Puntuación de la región (`uli`) | +1.1 | +1.1 |
| Áreas con valor | 14,200 de 14,252 manzanas | 12,690 de 14,988 lotes |
| Mediana (P25–P75), ponderada | 457 m (358 m – 571 m) | 509 m (399 m – 837 m) |
| Rango | 53 m – 9,533 m | 101 m – 2,485 m |
| Puntuación: mediana (P25–P75) (`uli`) | +2.2 (+1.1 – +2.7) | +1.3 (+0.2 – +2.2) |

*Distribuciones: manzanas de la región de estudio ponderadas por su población censal (2020); lotes de Condesa con igual peso (3.2 residentes supuestos por lote). Los valores de la región son los que GHSCI reporta para cada región en conjunto.*

- Región de estudio: Las manzanas miden en promedio 677 m de perímetro.
- Condesa: Las manzanas miden en promedio 712 m de perímetro.
- Para la región de estudio en su conjunto, el valor es 677 m; en Condesa, 712 m. La puntuación de Condesa queda 1.1 puntos por encima del promedio de la región de estudio (+1.1 para la región de estudio).

## Mapa

![Tamaño de manzana (perímetro)](../../figures/es/block_size.png)

*Mapa. Tamaño de manzana (perímetro): valor medido (m) por manzana en la región de estudio y por lote en Condesa (recuadro). Clases del tablero; los colores favorables son los claros (menor es mejor).*

## Advertencias y pendientes

- La hoja señala que es muy importante dado que Condesa se compone de múltiples fraccionamientos cerrados.
