# 3. Recetas de método

Cada receta enuncia una sola vez un método compartido, en teoría (qué se calcula) y en práctica (dónde lo calcula GHSCI). Termina con lo que una nueva implementación necesita conservar para recalcularlo. Las entradas de indicadores citan estas recetas por número.

<a id="r1"></a>
## R1. Puntos de muestra y red peatonal

**Teoría.** El entorno vivible se mide en los lugares desde los que la gente vive y camina: puntos cada 30 m a lo largo de la red peatonal. Cada punto está sobre un tramo entre dos nodos `n1` y `n2`, a distancias `d1` y `d2` de ellos a lo largo del tramo. La distancia por la red desde un punto es la menor de las dos rutas por sus nodos extremos.

**Práctica.**

- La red se construye con OSMnx a partir de la consulta peatonal configurada, que en Mexicali conserva el acceso privado y cerrado, con `retain_all` para conservar los fraccionamientos cerrados desconectados. Se eliminan los ramales sin salida más cortos que la mitad del intervalo de muestreo ([`process/subprocesses/_03_create_network_resources.py:1261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_03_create_network_resources.py#L1261) `prune_short_dangles()`).
- Se generan puntos cada `point_sampling_interval` = 30 m a lo largo de cada tramo, desde su inicio, excluyendo vías troncales y vías con `foot = no` ([`process/subprocesses/_07_locate_origins_destinations.py:16`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_07_locate_origins_destinations.py#L16) `nearest_node_locations()`).
- Se eliminan los puntos duplicados en los cruces y los puntos dentro de espacios abiertos, y el conjunto se restringe a la región de estudio urbana.
- Como está activado `sampling.sample_unpopulated_areas`, se conservan puntos donde no hay población registrada (Condesa). Se agrega un punto por lote de Condesa, ajustado al tramo más cercano a menos de 100 m ([`MX_Mexicali_2025_ULI.yml:108`](../data/MX_Mexicali_2025_ULI.yml#L108)). Los lotes a más de 100 m de una calle mapeada están en fraccionamientos cuyas calles no están en OpenStreetMap; se dejan sin valor en lugar de atribuirles un acceso que no tienen.

El análisis tiene 154,239 puntos de muestra.

**Recálculo.** Conserve los puntos con sus `n1`, `n2`, `d1`, `d2` y el grafo de la red (tramos con su longitud). Una edición de la red cambia el grafo y los puntos de los tramos nuevos.

<a id="r2"></a>
## R2. Distancia por la red al destino más cercano, censurada

**Teoría.** Para un conjunto de destinos `D`, unidos a la red en los nodos extremos de su tramo más cercano con sus desplazamientos, la distancia de un nodo es `D(n) = mín sobre destinos (distancia por la red(n, nodo) + desplazamiento)`. La distancia del punto es

```text
d(p) = mín( D(n1) + d1 ,  D(n2) + d2 )
```

Las distancias se buscan en bandas (300, 500, 1,000, 1,500 m) y se censuran en la mayor: un nodo sin destino a 1,500 m no tiene distancia, y tampoco el punto. El valor de un punto puede exceder 1,500 m hasta por su desplazamiento a lo largo del tramo.

**Práctica.**

- El ruteo es no dirigido sobre la longitud de los tramos: `pgr_drivingDistance` de pgRouting o, en memoria, un Dijkstra desde una superfuente por conjunto de destinos, limitado a la banda mayor ([`process/subprocesses/_accessibility_spec.py:955`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L955) `_banded_distances()`, [`process/subprocesses/_accessibility_spec.py:1272`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1272) `_nearest_distances_inmemory()`). En cada banda mayor solo se vuelven a rutear los orígenes que aún no alcanzan todos los destinos.
- Las distancias de los puntos se toman de las distancias de los nodos ([`process/subprocesses/setup_sp.py:938`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L938) `create_full_nodes()`, [`process/subprocesses/setup_sp.py:1003`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1003) `process_distant_nodes()`).
- Cada destino es una especificación configurada ([`MX_Mexicali_2025_ULI.yml:464`](../data/MX_Mexicali_2025_ULI.yml#L464)). Su distancia es `sp_walk_nearest_node_<nombre>` en los puntos y `avg_walk_dist_<nombre>` en las áreas.

**Recálculo.** Agregar o quitar un destino cambia `d` solo donde pasa a ser, o deja de ser, el más cercano. Ejecute un Dijkstra desde los destinos modificados, limitado a 1,500 m, y tome el mínimo con la distancia almacenada; una eliminación requiere el siguiente más cercano, así que almacene el segundo más cercano o vuelva a rutear localmente.

<a id="r3"></a>
## R3. Acceso por bandas y lejanía de una desamenidad

**Teoría.** Acceso binario a una distancia `D`: `a = 1` si `d ≤ D`, si no 0; una distancia faltante (nada a 1,500 m) vale 0. Para una desamenidad (`direction: avoid`), el indicador es la lejanía: `b = 1 − a`, de modo que no encontrar nada vale 1. Para un área, el porcentaje de sus puntos de muestra con acceso, `pct_access_walk_<nombre>_<D>m` (o `pct_beyond_…`).

**Práctica.** [`process/subprocesses/_accessibility_spec.py:1438`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1438) `sample_point_access()`, [`process/subprocesses/setup_sp.py:1263`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1263) `binary_access_score()`. Una especificación puede fijar sus propias distancias, como la gasolinera (250 m).

<a id="r4"></a>
## R4. Diversidad de lo alcanzable

**Teoría.** Para un conjunto de `k` subtipos configurados, `c_g` es el número de destinos distintos del subtipo `g` alcanzables a la distancia `D`. Entonces

```text
p_g = c_g / Σ c          H = − Σ_{p_g > 0} p_g · ln p_g  /  ln k          (0 … 1)
R   = #{g : c_g > 0} / k                                                  (riqueza)
```

`k` es el número de subtipos configurados, no el de los presentes, de modo que la puntuación es comparable entre lugares. No alcanzar nada, o un solo subtipo, vale 0. Los conteos de un punto se interpolan desde sus nodos extremos, `c(p) = Σ_i (1 − d_i/(d1 + d2)) · c(n_i)`, por lo que pueden ser fraccionarios.

**Práctica.** [`process/subprocesses/_accessibility_spec.py:448`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L448) `diversity_sets()`, [`process/subprocesses/_accessibility_spec.py:1085`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1085) `_banded_counts()`, [`process/subprocesses/_accessibility_spec.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L615) `normalised_entropy()`, [`process/subprocesses/_accessibility_spec.py:642`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L642) `richness()`. Los conjuntos se configuran en [`MX_Mexicali_2025_ULI.yml:595`](../data/MX_Mexicali_2025_ULI.yml#L595). El ULI usa `sp_walk_diversity_<conjunto>_500m`.

**Recálculo.** Un destino agregado a menos de `D` de un punto suma 1 al conteo de su subtipo; recalcule `H` en los puntos afectados.

<a id="r5"></a>
## R5. Áreas de servicio en línea recta

**Teoría.** `d(p)` es la distancia en línea recta a la estación más cercana, buscada hasta `max_distance`. Más allá no hay valor.

**Práctica.**

- Cada especificación lee su propio archivo y filtro, recortado a la región de estudio ampliada por `max_distance` y fuera de la región de exclusión ([`process/subprocesses/_euclidean_accessibility.py:66`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L66) `resolve_spec()`, [`process/subprocesses/_euclidean_accessibility.py:177`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L177) `import_destinations()`).
- La estación más cercana se encuentra con una búsqueda KNN ([`process/subprocesses/_euclidean_accessibility.py:247`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L247) `nearest_distances()`).
- Los resultados son `sp_euclid_dist_<nombre>` y `avg_euclid_dist_<nombre>` ([`MX_Mexicali_2025_ULI.yml:679`](../data/MX_Mexicali_2025_ULI.yml#L679)).

<a id="r6"></a>
## R6. Nivel de estrés del tráfico y red ciclista de bajo estrés

**Teoría.** Cada tramo recibe un nivel de estrés del tráfico (LTS) de 1 (apto para todos) a 4, según su infraestructura ciclista, velocidad y tránsito supuesto. La red de bajo estrés son los tramos con LTS ≤ 2 donde se permite circular en bicicleta (o empujarla). La distancia al destino más cercano por ella sigue R2, con bandas de 500, 1,000, 2,000 y 5,000 m. Las reglas están en la entrada [Red ciclista por nivel de estrés del tráfico](entries/lts_network.md).

**Práctica.** [`process/subprocesses/_cycling_lts_network.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_lts_network.py#L615) `assign_lts()`, [`process/subprocesses/_cycling_lts_network.py:685`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_lts_network.py#L685) `add_impedance()`, [`process/subprocesses/_cycling_accessibility.py:461`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_cycling_accessibility.py#L461) `cycling_poi_distance()`. Resultado: `sp_cycle_safe_nearest_node_<destino>`.

<a id="r7"></a>
## R7. Vinculación de indicadores preparados externamente

**Teoría.** Un valor preparado fuera de GHSCI para un conjunto de áreas se une a las áreas de referencia que le corresponden y luego se replica a los puntos de muestra que contienen esas áreas, para puntuarlo como cualquier otro indicador.

**Práctica.**

- **Emparejamiento por identificador** (`match: id`, UTCI) o **por geometría** (`match: geometry`, el archivo de los paquetes de trabajo, que no trae identificadores) ([`process/subprocesses/_linkage_indicators.py:403`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L403) `match_by_geometry()`). Por geometría se intenta primero una coincidencia exacta normalizada; si no la hay, el área de referencia que contiene la mayor parte, si es al menos la mitad.
- Las partes emparejadas con una misma área se combinan como media ponderada por área ([`process/subprocesses/_linkage_indicators.py:479`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L479) `combine_matched()`).
- `null_as` rellena los valores faltantes y después `mask` anula los poco confiables ([`process/subprocesses/_linkage_indicators.py:512`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L512) `apply_rules()`).
- **A los puntos de muestra:** desde la primera capa configurada que tenga un valor, por contención o a una distancia ([`process/subprocesses/_linkage_indicators.py:537`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_linkage_indicators.py#L537) `sample_point_values()`), lo que da `sp_<prefijo><columna>`. Son valores replicados: todos los puntos de un área tienen el valor de esa área.

<a id="r8"></a>
## R8. Earth Engine: vulnerabilidad al calor y grandes espacios verdes

**Teoría.**

- **GUHVI** (Turner et al. 2025) combina exposición, sensibilidad y capacidad de adaptación, cada una media de insumos normalizados mín.–máx. a 0–100 dentro de la región. Los detalles están en la entrada [GUHVI y sus insumos](entries/guhvi.md).
- **Gran espacio verde público urbano** es el espacio público abierto de al menos 1 ha con NDVI medio anual ≥ 0.2.

**Práctica.** [`process/subprocesses/_earth_engine_indicators.py:846`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_earth_engine_indicators.py#L846) `guhvi_analysis()`, [`process/subprocesses/_earth_engine_indicators.py:1105`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_earth_engine_indicators.py#L1105) `normalise_band()`. Los puntos de muestra toman el valor de la celda GUHVI que los contiene. El acceso a grandes espacios verdes sigue R2 y R3 a 500 m. Requieren el contenedor de Earth Engine y `gee: true`.

<a id="r9"></a>
## R9. Caminabilidad y su atenuación por confort térmico

**Teoría.**

```text
DL   = a_mercado_alimentos_frescos(300) + a_conveniencia(300) + a_transporte(300)   (0 … 3)
W    = z(DL) + z(densidad de población) + z(densidad de intersecciones)
         z(x) = (x − media(x)) / de(x), sobre todos los puntos de muestra urbanos (de muestral)
h′   = recortar( (UTCI − 30) / (50 − 30), 0, 1 )
W_tm = rango_percentil(W) · (1 − λ · h′),   λ = 0.5
```

Las densidades son promedios del vecindario a 1,000 m por la red. El rango percentil promedia los empates y está en (0, 1]. Atenuar por multiplicación significa que la sombra no compensa no tener a dónde caminar: un lugar sin nada al alcance puntúa bajo por fresco que sea.

**Práctica.** [`process/subprocesses/_11_neighbourhood_analysis.py:116`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_11_neighbourhood_analysis.py#L116) `compute_nodes_pop_intersect_density()`, [`process/subprocesses/_walkability_variants.py:275`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L275) `compute_variants()`, [`process/subprocesses/_walkability_variants.py:270`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L270) `percentile_rank()`, [`process/subprocesses/_walkability_variants.py:261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L261) `rescale()` ([`MX_Mexicali_2025_ULI.yml:909`](../data/MX_Mexicali_2025_ULI.yml#L909)). Los límites con que se reescaló cada medida de calor se registran en el comentario de la tabla `sample_points_walkability`. Los percentiles 5 y 95 observados del UTCI diurno fueron 43.8 y 46.0 °C.

<a id="r10"></a>
## R10. Transformaciones: umbrales suaves y escalas escalonadas

**Teoría.** Una distancia entra en el índice a través de una transformación, de modo que estar más cerca cuenta, pero cada vez menos más allá de un umbral:

```text
umbral suave:     s(d) = 1 / (1 + exp( k · (d − t) / t )),   k = 5
                  s(0) ≈ 0.993,  s(t) = 0.5,  s(2t) ≈ 0.007;  d faltante → 0
escala escalonada: s(d) = puntuación del primer escalón con d ≤ distancia;  más allá o faltante → puntuación «más allá»
```

Por ejemplo, con un umbral de 300 m, 150 m vale 0.92, 300 m vale 0.50 y 450 m vale 0.08. GHSCI advierte si la distancia de censura es menor que `2t`. Por eso las distancias se buscan hasta 1,500 m (cinco veces 300 m) y las estaciones de policía hasta 45 km.

**Práctica.** [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`, [`process/subprocesses/_composite_index.py:474`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L474) `stepped_score()`, [`process/subprocesses/_composite_index.py:1637`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1637) `prepare()`. La `transform` de cada indicador está en [`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019).

<a id="r11"></a>
## R11. Normalización: el Índice Ajustado de Mazziotta–Pareto (AMPI)

**Teoría.** Cada indicador preparado `x` (transformado cuando tiene transformación) se reescala contra metas:

```text
r = 100 ± 60 · (x − Ref) / (Máx − Mín)        + si mayor es mejor, − si menor es mejor
Ref = media de x sobre todos los puntos de muestra de la región de estudio
Mín, Máx = Ref ∓ (sup − inf) / 2              inf, sup = mínimo y máximo observados
```

Así `Máx − Mín` es el rango observado, y las puntuaciones de cada indicador abarcan 60 puntos, con el promedio de la región de estudio en 100.

- Abarcan exactamente de 70 a 130 solo cuando el promedio queda a medio camino entre el mínimo y el máximo observados.
- El intervalo de un indicador asimétrico queda descentrado. El transporte público a menos de 300 m promedia 0.06 en un rango de 0 a 0.99, así que sus puntuaciones van de 96 a 156.

Esta forma centrada en la referencia es la que Mazziotta y Pareto dan para puntuar respecto de un valor de referencia. En su AMPI básico, en cambio, `Ref` es el punto medio de metas fijas, `r = 70 + 60·(x − Mín)/(Máx − Mín)`, de modo que todo indicador abarca exactamente de 70 a 130 ([R15](#r15)).

Un indicador con metas configuradas usa esas. Los subíndices GUHVI tienen metas de 0 y 100, pero su `Ref` sigue siendo el promedio de la región de estudio.

El ULI de 2019 comprimía los valores atípicos a no más de 3 DE de la media (Higgs et al. 2019), porque las puntuaciones z no tienen límites. Aquí no se hace: las metas de mínimo y máximo del AMPI ya fijan en 60 puntos el intervalo de cada indicador (`outliers: none`). Un indicador que no varía se descarta con una advertencia. La polaridad se configura o se infiere del nombre de la variable.

**Práctica.** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:285`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L285) `infer_polarity()`. Las metas usadas se escriben en `MX_Mexicali_2025_ULI_composite_<índice>_parameters.yml`, publicado con este manual ([`data/`](../data/)) y tabulado en el [Anexo C](C_goalposts.md). Ahí se registran también la asimetría, la curtosis y la proporción de empates de cada indicador (`distribution`).

<a id="r12"></a>
## R12. Agregación: dominios, indicadores compartidos e índice

**Teoría.** El índice combina puntuaciones con la fórmula de Mazziotta–Pareto: la media de las puntuaciones, menos una penalización que crece con su desigualdad. Así, ir bien en algunos componentes no compensa del todo ir mal en otros. En lo que sigue aparecen tres términos: *peso*, *parte* y *peso efectivo*. Solo el primero viene del método publicado, y vale 1 en todo el índice:

| | Higgs et al. (2019) | Mazziotta y Pareto (2022) | Este índice |
|---|---|---|---|
| Estructura | 7 indicadores en un solo conjunto | cualquiera | indicadores → 6 dominios → índice, con la misma fórmula en cada nivel |
| Fórmula | `z̄ − s²/z̄` | `M − S·cv`, con M y S ponderadas | `M − S·cv`, con M y S ponderadas |
| **Peso** (`weight`) | ninguno (todos iguales) | un peso por componente | **1 para todo indicador y todo dominio**: con pesos iguales se reproduce exactamente la fórmula de 2019 |
| **Parte** (`share`) | – | – | propia, no está en ninguna de las dos fuentes: un indicador que la hoja de variables ubica en `k` dominios cuenta `1/k` en cada uno (½ en dos, ⅓ en tres) |
| **Peso efectivo** | – | – | una consecuencia, no un ajuste: la parte del nivel medio del índice que resulta para cada indicador |

En las fórmulas, cada indicador pesa `peso × parte` en un dominio. Eso es 1 para un indicador de un solo dominio y `1/k` para uno compartido por `k`, de modo que en total no cuenta más que un indicador de un solo dominio:

```text
w_i = weight_i · share_{i,d} / Σ_j weight_j · share_{j,d}       (sobre los indicadores con valor)
M   = Σ w_i r_i        S = √( Σ w_i (r_i − M)² )        cv = S / M
dominio = M − S · cv                       (penalización S·cv: el desequilibrio baja la puntuación)
índice  = lo mismo sobre los seis dominios puntuados, cada uno con peso W_d = 1
puntuación reportada = puntuación − 100    (centre: 0; la penalización se reporta tal cual)
```

La penalización divide entre la media, por lo que las puntuaciones se calculan en 100 y se reportan menos 100. Un punto se puntúa solo donde todos los indicadores de un dominio y todos los dominios tienen valor (`min_valid`: todos).

Los dominios cuentan por igual, así que un indicador de un dominio con pocos miembros cuenta más en el índice que uno de un dominio concurrido. El **peso efectivo** de un indicador es su parte del nivel medio del índice:

```text
e_i = Σ_d (W_d / Σ W) · (weight_i · share_{i,d} / Σ_j weight_j · share_{j,d})
```

En Mexicali van de 1.7% a 6.2%. Los pesos efectivos describen solo el nivel medio: la penalización depende de los valores.

**Pesos personalizados en el tablero.** El panel de ajustes multiplica estos pesos, de 0 (se deja de lado) a 3, para cualquier dominio y cualquier indicador. El multiplicador de un indicador escala por igual cada una de sus partes. En el navegador el índice se recalcula entonces con la misma fórmula, pero a partir de las puntuaciones promedio de los indicadores de cada área (el *índice de los promedios*). Las puntuaciones publicadas, en cambio, son el *promedio de los índices* de los puntos de muestra del área ([R13](#r13)). Incluso con pesos iguales los dos difieren un poco. En los resultados de septiembre, la diferencia mediana es de +0.4 puntos en manzanas y de 0.0 en lotes de Condesa, y sube a +1.0 en AGEB. Por eso el tablero presenta una puntuación ponderada como exploratoria. [R15](#r15) la convierte en un recálculo exacto por construcción.

**Práctica.** [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:891`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L891) `share_of()`, [`process/subprocesses/_composite_index.py:1165`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1165) `effective_weights()`; en el tablero, `ampi()` en `dashboard/js/uli.js`.

**Variantes.** `uli_plain` sustituye la caminabilidad atenuada por la caminabilidad sola y activa el confort térmico como indicador del entorno medioambiental, contra sus propias metas ([`process/subprocesses/_composite_index.py:965`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L965) `expand_variants()`).

<a id="r13"></a>
## R13. De los puntos de muestra a las áreas

**Teoría.** Las puntuaciones se calculan en los puntos de muestra y luego se promedian. La puntuación del índice de un área es la media de las puntuaciones del índice de sus puntos, no un compuesto de las puntuaciones medias de dominio del área.

| Área | Valor |
|---|---|
| Cuadrícula de 100 m | media no ponderada de los puntos de muestra de la celda |
| AGEB, región (región de estudio) | media de las celdas ponderada por `pop_est × parte del área` |
| Manzanas | media no ponderada de los puntos de muestra a menos de 30 m |
| Lotes de Condesa | media no ponderada de los puntos de muestra a menos de 15 m |
| Fraccionamientos, región (Condesa) | media de los lotes (3.2 residentes cada uno) por parte del área |

Las columnas de acceso (`pct_*`) se multiplican por 100 al agregarse.

**Práctica.** [`process/subprocesses/_12_aggregation.py:1047`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L1047) `_propagate_sample_point_columns()`, [`process/subprocesses/_12_aggregation.py:666`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L666) `custom_aggregation()`, [`process/subprocesses/_12_aggregation.py:951`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_12_aggregation.py#L951) `_custom_area_query()`, [`process/subprocesses/_composite_index.py:2256`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2256) `propagate()`. Los planes de agregación se registran en la tabla `aggregation_plans` de la base de datos.

<a id="r14"></a>
## R14. Metas congeladas y recálculo de un escenario

Las metas hacen comparables las puntuaciones: un escenario puntuado contra las metas de la línea base está en la misma escala, y sus puntuaciones pueden salir del rango 70–130 si mejora lo mejor observado. Para recalcular un punto de muestra después de un cambio, por ejemplo un parque nuevo, una calle sombreada o una escuela nueva:

```python
params = yaml.safe_load(open('MX_Mexicali_2025_ULI_composite_uli_parameters.yml'))

def indicator_score(i, raw):                    # raw: el valor medido del punto
    spec = params['indicators'][i]
    x = transform(spec['transform'], raw)        # R10: umbral suave, escalones o tal cual
    sign = 1 if spec['polarity'] == 'positive' else -1
    return 100 + sign * 60 * (x - spec['reference']) / (spec['max'] - spec['min'])

def mpi(scores, weights):                        # R12
    w = {i: weights[i] / sum(weights[j] for j in scores) for i in scores}
    M = sum(w[i] * scores[i] for i in scores)
    S = (sum(w[i] * (scores[i] - M) ** 2 for i in scores)) ** 0.5
    return M - S * S / M

r = {i: indicator_score(i, raw[i]) for i in params['indicators']}
domains = {d: mpi({i: r[i] for i in r if d in params['indicators'][i]['domains']},
                  {i: params['indicators'][i]['weight'] * params['indicators'][i]['domains'][d]
                   for i in r if d in params['indicators'][i]['domains']})
           for d in params['domains']}
uli = mpi(domains, params['domains']) - 100     # se reporta en puntos respecto al promedio
```

Después se promedia a las áreas como en R13. Una comprobación útil de una nueva implementación: volver a puntuar los valores medidos de la línea base contra estas metas debería reproducir el `sp_index_uli` publicado (este manual no ha hecho esa comprobación, que requiere las tablas de puntos de muestra de la base de datos). GHSCI lo hace con `r.composite_index(goalposts=…)` ([`process/subprocesses/_composite_index.py:1948`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1948) `load_goalposts()`).

Qué cambia en cada caso:

- **Un destino** (comercio, escuela, parada): recalcule sus distancias (R2), los conteos de diversidad (R4) y el puntaje de vida cotidiana de la caminabilidad (R9) a su alrededor.
- **Sombra, vegetación o materiales:** el UTCI y el NDVI vinculados de las áreas afectadas (R7), y luego la atenuación de la caminabilidad (R9).
- **Calles o cruces:** la red y, por tanto, toda distancia cerca del cambio (R2), la densidad de intersecciones (R9) y, para la bicicleta, el LTS (R6).
- **Nuevos residentes:** la densidad de población (R9) y los pesos de población en las áreas (R13).

Para recalcular áreas pequeñas con pesos del usuario, como lo requiere una herramienta interactiva de planeación, y en una escala de 0 a 100, véase [R15](#r15).

<a id="r15"></a>
## R15. Recálculo con pesos del usuario en una escala de 0 a 100 (propuesta)

*Una propuesta para la herramienta de Reimagina Urbano, que todavía no es el índice publicado. El índice publicado sigue siendo el de R11 a R14. Las metas que siguen esperan la confirmación del equipo. Una nota para los financiadores expone el razonamiento: [`docs/notes/uli_0_100_scale_and_weights_en.md`](../../notes/uli_0_100_scale_and_weights_en.md) (en inglés).*

**Teoría.** Las puntuaciones publicadas son relativas: 0 es el promedio de la región de estudio. Para situar a Mexicali, a Condesa y a cada manzana o lote en una misma escala, sin una región de referencia, cada indicador se puntúa contra **metas fijas**. Su `Mín` es un piso (por ejemplo, ninguna escuela al alcance) y su `Máx` una meta (una a la puerta). Es el AMPI básico de Mazziotta y Pareto, así que la agregación no cambia; solo cambian las metas y la escala en que se reporta.

```text
1. indicador   x  = recortar(x, Mín, Máx)
               r  = 70 + 60 · (x − Mín)/(Máx − Mín)      mayor es mejor
               r  = 130 − 60 · (x − Mín)/(Máx − Mín)     menor es mejor
2. dominio     R12 sobre r, con peso × parte fijos
3. índice      R12 sobre las puntuaciones de los dominios, con los pesos de dominio del usuario W_d (1 por omisión)
4. reporte     s  = (r − 70) / 0.6                       de 0 a 100, para indicadores, dominios e índice
```

El paso 4 es un reetiquetado lineal de la escala de 70 a 130. De forma equivalente, a partir de puntuaciones de 0 a 100 con media ponderada `M` y desviación estándar `S`:

```text
puntuación = M − 0.6 · S² / (70 + 0.6 · M)
```

- **No use `M − S²/M` sobre la escala de 0 a 100.** No es la misma fórmula, y con puntuaciones bajas la penalización se vuelve enorme.
- **Límites.** Con los insumos recortados a las metas, la puntuación queda entre 0 y 100, pues `S² ≤ M(100 − M)`. Vale 100 solo cuando todos los insumos valen 100, y 0 solo cuando todos valen 0. Es igual a la media cuando los insumos están equilibrados.

**Los pesos del usuario** se aplican solo a los seis dominios, como los controles deslizantes del AARP Livability Index se aplican a sus categorías:

- Solo importan sus proporciones, y 0 retira un dominio.
- Entran tanto en la media como en la desviación estándar, así que un dominio débil con menos peso también suma menos a la penalización (Mazziotta y Pareto 2022).
- Los pesos de los indicadores se mantienen en 1 × parte, para que el índice conserve su significado mientras el usuario expresa sus prioridades.
- El índice es el de pesos iguales por dominio, que es el valor por omisión; un resultado ponderado es la visión propia del usuario.

**Áreas pequeñas y regiones.**

- **Un área pequeña** (manzana o lote) se puntúa a partir de los promedios de sus indicadores *tal como se puntúan*. Por ejemplo, se usa el acceso promedio con umbral suave a una escuela ([R10](#r10)), no la distancia promedio a ella. `r` es lineal en `x`, así que estos promedios dan exactamente la puntuación promedio del área en cada indicador.
- **Un área mayor** (AGEB, fraccionamiento, Condesa, Mexicali) es la media ponderada por población de las puntuaciones de sus áreas pequeñas ([R13](#r13)).
- **¿Por qué no puntuar directamente los promedios de toda una región?** Promediar sobre un área grande empareja sus desequilibrios antes de que la penalización los vea. En los resultados de septiembre eso favorece a Mexicali en 4.3 puntos y a Condesa en 1.9.
- **Un escenario** cambia los promedios de un área y repite los pasos 1 a 4. Las metas son fijas, así que ninguna otra área se mueve, y la línea base se puntúa de la misma manera.

**Metas propuestas** ([`data/uli_100_goalposts_proposed.csv`](../data/uli_100_goalposts_proposed.csv)):

- Los puntajes de acceso, las proporciones de diversidad y las proporciones con acceso van de 0 a 1, los espacios azules naturales de 60 a 100 (su escala) y los subíndices GUHVI de 0 a 100.
- Tres metas se fijan por criterio: NDVI de 0 a 0.3; vialidad principal a menos de 300 m, de 4 km a 0 (menor es mejor); perímetro de manzana, de 2 km a 400 m (menor es mejor). Variar cada una mueve la puntuación de la región de estudio a lo sumo 1.2 puntos.
- Dos indicadores siguen siendo relativos por construcción: los subíndices GUHVI, escalados entre el mínimo y el máximo de la ciudad, y la caminabilidad, un rango dentro de Mexicali.

**Ejemplo resuelto: una manzana mediana** (`0200200010184042`; pesos de dominio iguales). Seguridad y protección, a partir de sus indicadores:

| Indicador | `x` (promedio del área) | Mín → Máx | Polaridad | Puntuación (0–100) | Parte |
|---|---|---|---|---|---|
| Vialidad principal a menos de 300 m | 1,983 m | 0 → 4,000 | menor | 50.4 | ½ |
| Perímetro de manzana | 547 m | 400 → 2,000 | menor | 90.8 | ⅓ |
| Estación de policía a menos de 2 km (suave) | 0.909 | 0 → 1 | mayor | 90.9 | ⅓ |
| Estación de bomberos a menos de 3 km (suave) | 0.961 | 0 → 1 | mayor | 96.1 | ⅓ |
| Alimentos a menos de 1.5 km en bicicleta de bajo estrés (suave) | 0.940 | 0 → 1 | mayor | 94.0 | ⅓ |

Los pesos son proporcionales a las partes, así que `M = 81.3`, `S = 19.0`, la penalización es `0.6·19.0²/(70 + 0.6·81.3) = 1.8` y el dominio puntúa **79.5**. El índice, a partir de los seis dominios:

| Dominio | M | S | Penalización | Puntuación |
|---|---|---|---|---|
| Entorno medioambiental | 23.8 | 18.5 | 2.4 | 21.4 |
| Ambiente construido | 49.6 | 38.6 | 9.0 | 40.6 |
| Desarrollo económico | 53.1 | 43.7 | 11.3 | 41.8 |
| Movilidad y transporte | 53.1 | 40.0 | 9.4 | 43.7 |
| Seguridad y protección | 81.3 | 19.0 | 1.8 | 79.5 |
| Infraestructura social | 36.8 | 29.4 | 5.6 | 31.2 |
| **Índice** (pesos iguales) | 43.0 | 18.0 | 2.0 | **41.0** |
| **Índice** (seguridad × 2) | 48.2 | 21.0 | 2.7 | **45.6** |

En la escala relativa publicada, esta manzana puntúa +1.0.

**Una implementación de referencia:**

```python
def indicator_score(x, lo, hi, polarity):           # paso 1, de 0 a 100
    x = min(max(x, lo), hi)
    s = 100 * (x - lo) / (hi - lo)
    return s if polarity == 'positive' else 100 - s

def mpi_100(scores, weights):                         # pasos 2 a 4 en 0-100
    total = sum(w for w in weights.values() if w > 0)
    w = {k: v / total for k, v in weights.items() if v > 0}
    M = sum(w[k] * scores[k] for k in w)
    S2 = sum(w[k] * (scores[k] - M) ** 2 for k in w)
    return M - 0.6 * S2 / (70 + 0.6 * M)

def uli_100(x, goalposts, params, domain_weights=None):
    """x: {indicador: promedio del área}; goalposts: {indicador: (mín, máx)};
    params: el archivo de parámetros (polaridad, y partes en 'domains')."""
    ind = params['indicators']
    s = {i: indicator_score(x[i], *goalposts[i], ind[i]['polarity']) for i in ind}
    domains = {
        d: mpi_100({i: s[i] for i in ind if d in ind[i]['domains']},
                   {i: ind[i]['weight'] * ind[i]['domains'][d]
                    for i in ind if d in ind[i]['domains']})
        for d in params['domains']
    }
    weights = {d: (domain_weights or {}).get(d, 1.0) for d in domains}
    return mpi_100(domains, weights), domains
```

**Cómo comprobar una implementación.** [`data/uli_100_test_vectors.csv`](../data/uli_100_test_vectors.csv) contiene ocho áreas: Mexicali, Condesa, y las manzanas y los lotes de Condesa en los percentiles 10, 50 y 90. Para cada una da:

- el promedio del área de cada indicador (`x__<id>`) y su puntuación de 0 a 100 (`s100__<id>`);
- la puntuación de cada dominio (`<dominio>_100`) y el índice (`uli_100`);
- el índice con cada dominio duplicado (`_x2`) y retirado (`_off`).

Una implementación debería reproducirlos salvo redondeo. Las dos filas de región puntúan los promedios propios de cada región, para comprobar la fórmula. Las puntuaciones que se reportan para Mexicali y Condesa son las medias ponderadas por población de sus áreas pequeñas: 41.6 y 19.7 en los resultados de septiembre.

**Práctica.** El prototipo [`build/manual/scale_0_100.py`](../../../build/manual/scale_0_100.py) recupera los promedios de cada área a partir de sus puntuaciones publicadas (de forma exacta en la malla de 100 m) y los vuelve a puntuar como se indica arriba. Reproduce `ampi()` del tablero con seis decimales. GHSCI puntúa el índice de esta forma en los puntos de muestra cuando un índice compuesto fija `scale: '0-100'`, que implica `reference: midpoint` y `clip: true`, y da `goalposts` a cada indicador: [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`. Puntuadas así, las ocho áreas de prueba coinciden con los valores de prueba con una diferencia menor a 0.00003 (`build/_work/scale_0_100/check_ghsci_scale.py`). La configuración de Mexicali aún no tiene un índice así: espera la confirmación de las metas.
