# 3. Recetas de método

Cada receta enuncia una sola vez un método compartido, en teoría (qué se calcula) y en práctica (dónde lo calcula GHSCI). Termina con lo que una nueva implementación necesita conservar para recalcularlo. Las entradas de indicadores citan estas recetas por número.

Los cálculos de los recuadros de teoría están escritos como Python breve, con nombres en palabras completas y un comentario de una oración (`# …`) antes de cada paso que dice qué hace. Muestran el cálculo para un punto de muestra; un nombre que empieza por `todos_` (como `todos_los_valores`) representa la misma medida en todos los puntos de muestra de la región de estudio. Están escritos para leerse y para servir de comprobación: el propio código de GHSCI, enlazado en *Práctica*, hace lo mismo sobre tablas completas.

<a id="r1"></a>
## R1. Puntos de muestra y red peatonal

**Teoría.** El entorno vivible se mide en los lugares desde los que la gente vive y camina: puntos cada 30 m a lo largo de la red peatonal. Cada punto está sobre un tramo (un trecho de calle o camino) entre dos nodos (cruces o extremos sin salida). La base de datos llama a esos nodos extremos `n1` y `n2`, y a las distancias del punto a ellos a lo largo del tramo, `d1` y `d2`. La distancia por la red desde un punto es la menor de las dos rutas, una que sale del tramo por cada nodo extremo.

**Práctica.**

- La red se construye con OSMnx a partir de la consulta peatonal configurada, que en Mexicali conserva el acceso privado y cerrado, con `retain_all` para conservar los fraccionamientos cerrados desconectados. Se eliminan los ramales sin salida más cortos que la mitad del intervalo de muestreo ([`process/subprocesses/_03_create_network_resources.py:1261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_03_create_network_resources.py#L1261) `prune_short_dangles()`).
- Se generan puntos cada `point_sampling_interval` = 30 m a lo largo de cada tramo, desde su inicio, excluyendo vías troncales y vías con `foot = no` ([`process/subprocesses/_07_locate_origins_destinations.py:16`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_07_locate_origins_destinations.py#L16) `nearest_node_locations()`).
- Se eliminan los puntos duplicados en los cruces y los puntos dentro de espacios abiertos, y el conjunto se restringe a la región de estudio urbana.
- Como está activado `sampling.sample_unpopulated_areas`, se conservan puntos donde no hay población registrada (Condesa). Se agrega un punto por lote de Condesa, ajustado al tramo más cercano a menos de 100 m ([`MX_Mexicali_2025_ULI.yml:108`](../data/MX_Mexicali_2025_ULI.yml#L108)). Los lotes a más de 100 m de una calle mapeada están en fraccionamientos cuyas calles no están en OpenStreetMap; se dejan sin valor en lugar de atribuirles un acceso que no tienen.

El análisis tiene 154,239 puntos de muestra.

**Recálculo.** Conserve los puntos con sus `n1`, `n2`, `d1`, `d2` y el grafo de la red (tramos con su longitud). Una edición de la red cambia el grafo y los puntos de los tramos nuevos.

<a id="r2"></a>
## R2. Distancia por la red al destino más cercano, censurada

**Teoría.** Cada destino de un conjunto (todos los supermercados, por ejemplo) se une a la red en los nodos extremos de su tramo más cercano, con el breve *desplazamiento* desde ese nodo hasta el destino mismo.

```python
# La distancia de un nodo es la ruta más corta por la red desde él hasta cualquier destino del conjunto, desplazamiento incluido.
distancia_nodo[nodo] = min(distancia_por_la_red(nodo, nodo_de_unión) + desplazamiento
                           for nodo_de_unión, desplazamiento in uniones_de_destinos)

# Un punto de muestra puede salir de su tramo por cualquiera de los dos extremos, así que su distancia es la menor de las dos rutas.
distancia_punto = min(distancia_nodo[n1] + d1, distancia_nodo[n2] + d2)
```

Las distancias se buscan en bandas (300, 500, 1,000, 1,500 m) y se *censuran* en la mayor: un nodo sin destino a 1,500 m no tiene distancia, y tampoco el punto. El valor de un punto puede exceder 1,500 m hasta por su distancia a lo largo del tramo hasta su nodo.

**Práctica.**

- El ruteo es no dirigido sobre la longitud de los tramos: `pgr_drivingDistance` de pgRouting o, en memoria, un Dijkstra desde una superfuente por conjunto de destinos, limitado a la banda mayor ([`process/subprocesses/_accessibility_spec.py:955`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L955) `_banded_distances()`, [`process/subprocesses/_accessibility_spec.py:1272`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1272) `_nearest_distances_inmemory()`). En cada banda mayor solo se vuelven a rutear los orígenes que aún no alcanzan todos los destinos.
- Las distancias de los puntos se toman de las distancias de los nodos ([`process/subprocesses/setup_sp.py:938`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L938) `create_full_nodes()`, [`process/subprocesses/setup_sp.py:1003`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1003) `process_distant_nodes()`).
- Cada destino es una especificación configurada ([`MX_Mexicali_2025_ULI.yml:464`](../data/MX_Mexicali_2025_ULI.yml#L464)). Su distancia es `sp_walk_nearest_node_<nombre>` en los puntos y `avg_walk_dist_<nombre>` en las áreas.

**Recálculo.** Agregar o quitar un destino cambia la distancia de un punto solo donde pasa a ser, o deja de ser, el más cercano. Ejecute un Dijkstra desde los destinos modificados, limitado a 1,500 m, y tome el mínimo con la distancia almacenada; una eliminación requiere el siguiente más cercano, así que almacene el segundo más cercano o vuelva a rutear localmente.

<a id="r3"></a>
## R3. Acceso por bandas y lejanía de una desamenidad

**Teoría.** El acceso por bandas es una medida de sí o no: ¿está el destino más cercano dentro de una distancia dada (la *banda*, por ejemplo 500 m)?

```python
# Un punto tiene acceso (1) si su destino más cercano está dentro de la banda, y no lo tiene (0) si está más lejos o no se encontró ninguno a 1,500 m.
acceso = 1 if distancia_punto is not None and distancia_punto <= banda else 0

# Para una desamenidad (direction: avoid), como una gasolinera, el indicador es en cambio estar más allá de la banda: 1 donde el acceso es 0.
lejanía = 1 - acceso

# Para un área, el indicador es el porcentaje de sus puntos de muestra con acceso (o con lejanía).
porcentaje_con_acceso = 100 * sum(acceso_en_cada_punto) / número_de_puntos
```

Las columnas de área se llaman `pct_access_walk_<nombre>_<banda>m` (o `pct_beyond_…`).

**Práctica.** [`process/subprocesses/_accessibility_spec.py:1438`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1438) `sample_point_access()`, [`process/subprocesses/setup_sp.py:1263`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/setup_sp.py#L1263) `binary_access_score()`. Una especificación puede fijar sus propias distancias, como la gasolinera (250 m).

<a id="r4"></a>
## R4. Diversidad de lo alcanzable

**Teoría.** Un conjunto de diversidad es una lista de subtipos configurados (para alimentos, por ejemplo: supermercado, mercado, panadería…). La diversidad pregunta qué tan *parejo* se reparte lo alcanzable entre todos ellos, con la entropía de Shannon normalizada, una medida habitual de uniformidad.

```python
# Contar, en cada nodo, los destinos distintos de cada subtipo alcanzables a 500 m por la red.
conteo_nodo[nodo] = {subtipo: alcanzables(nodo, subtipo, 500) for subtipo in subtipos}

# El conteo de un punto combina los de sus dos nodos extremos, con más peso para el más cercano, así que puede ser fraccionario.
conteo_punto = {subtipo: (1 - d1 / (d1 + d2)) * conteo_nodo[n1][subtipo]
                         + (1 - d2 / (d1 + d2)) * conteo_nodo[n2][subtipo]
                for subtipo in subtipos}

# La proporción de cada subtipo es su conteo dividido entre el conteo total de todos los subtipos.
total = sum(conteo_punto.values())
proporciones = [conteo / total for conteo in conteo_punto.values() if conteo > 0]

# La diversidad va de 0 (un solo subtipo o nada al alcance) a 1 (todos los subtipos configurados en igual número).
diversidad = -sum(p * math.log(p) for p in proporciones) / math.log(len(subtipos))

# La riqueza, que se reporta al lado, es la parte de los subtipos configurados con al menos un destino al alcance.
riqueza = sum(1 for conteo in conteo_punto.values() if conteo > 0) / len(subtipos)
```

El divisor es el número de subtipos *configurados*, no el de los presentes, de modo que la puntuación es comparable entre lugares: alcanzar dos de siete subtipos de alimentos no puntúa como si esos dos fueran todos.

**Práctica.** [`process/subprocesses/_accessibility_spec.py:448`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L448) `diversity_sets()`, [`process/subprocesses/_accessibility_spec.py:1085`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L1085) `_banded_counts()`, [`process/subprocesses/_accessibility_spec.py:615`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L615) `normalised_entropy()`, [`process/subprocesses/_accessibility_spec.py:642`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_accessibility_spec.py#L642) `richness()`. Los conjuntos se configuran en [`MX_Mexicali_2025_ULI.yml:595`](../data/MX_Mexicali_2025_ULI.yml#L595). El ULI usa `sp_walk_diversity_<conjunto>_500m`.

**Recálculo.** Un destino agregado a menos de 500 m de un punto suma 1 al conteo de su subtipo; recalcule la diversidad en los puntos afectados.

<a id="r5"></a>
## R5. Áreas de servicio en línea recta

**Teoría.** La distancia de un punto de muestra es la distancia en línea recta a la estación más cercana (de policía o de bomberos), buscada solo hasta el límite de búsqueda configurado, `max_distance`. Un punto sin estación dentro de ese límite queda sin valor.

**Práctica.**

- Cada especificación lee su propio archivo y filtro, recortado a la región de estudio ampliada por `max_distance` y fuera de la región de exclusión ([`process/subprocesses/_euclidean_accessibility.py:66`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L66) `resolve_spec()`, [`process/subprocesses/_euclidean_accessibility.py:177`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L177) `import_destinations()`).
- La estación más cercana se encuentra con una búsqueda KNN ([`process/subprocesses/_euclidean_accessibility.py:247`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_euclidean_accessibility.py#L247) `nearest_distances()`).
- Los resultados son `sp_euclid_dist_<nombre>` y `avg_euclid_dist_<nombre>` ([`MX_Mexicali_2025_ULI.yml:679`](../data/MX_Mexicali_2025_ULI.yml#L679)).

<a id="r6"></a>
## R6. Nivel de estrés del tráfico y red ciclista de bajo estrés

**Teoría.** Cada tramo recibe un nivel de estrés del tráfico (LTS) de 1 (apto para todos) a 4, según su infraestructura ciclista, velocidad y tránsito supuesto. La red de bajo estrés son los tramos con LTS 1 o 2 donde se permite circular en bicicleta (o empujarla). La distancia al destino más cercano por ella sigue R2, con bandas de 500, 1,000, 2,000 y 5,000 m. Las reglas están en la entrada [Red ciclista por nivel de estrés del tráfico](entries/lts_network.md).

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

**Teoría.** La caminabilidad combina tres cosas que hacen práctico caminar: destinos cotidianos cerca, suficiente gente viviendo alrededor para sostenerlos y una red de calles conectada. Con el calor de Mexicali, el índice publicado reduce luego la caminabilidad donde el confort térmico diurno es malo.

```python
# La vida cotidiana cuenta cuántos de tres destinos cotidianos tienen uno a 300 m (cada uno 1 o 0), de 0 a 3.
vida_cotidiana = mercado_de_alimentos_frescos_a_300m + tienda_de_conveniencia_a_300m + transporte_público_a_300m

# Una puntuación estándar (puntuación z) dice a cuántas desviaciones estándar por encima (+) o por debajo (−) del promedio de todos los puntos de muestra urbanos está un valor.
def puntuación_estándar(valor, todos_los_valores):
    return (valor - statistics.mean(todos_los_valores)) / statistics.stdev(todos_los_valores)

# La caminabilidad suma las tres puntuaciones estándar, para que cada parte cuente por igual sean cuales sean sus unidades.
caminabilidad = (puntuación_estándar(vida_cotidiana, todos_vida_cotidiana)
                 + puntuación_estándar(densidad_de_población, todos_densidad_de_población)
                 + puntuación_estándar(densidad_de_intersecciones, todos_densidad_de_intersecciones))

# La incomodidad térmica sitúa la temperatura sentida diurna (UTCI, °C) en una escala que vale 0 a 30 °C y 1 a 50 °C, y deja los valores más frescos o más calurosos en 0 o 1.
incomodidad_térmica = min(max((utci_diurno - 30) / (50 - 30), 0), 1)

# El rango de caminabilidad es la parte de los puntos de muestra urbanos que no son más caminables que este, de apenas más de 0 a 1.
rango_de_caminabilidad = sum(otro <= caminabilidad for otro in todos_caminabilidad) / len(todos_caminabilidad)

# El peso del calor es lo máximo que el calor puede quitar: la mitad del rango a 50 °C o más, nada a 30 °C o menos.
peso_del_calor = 0.5

# La caminabilidad con calor es el rango de caminabilidad, reducido en proporción a la incomodidad térmica.
caminabilidad_con_calor = rango_de_caminabilidad * (1 - peso_del_calor * incomodidad_térmica)
```

- La **desviación estándar** mide qué tan dispersos están los valores alrededor de su promedio: por lo común, unas dos terceras partes de los valores quedan a menos de una desviación estándar de él. Las puntuaciones estándar ponen en pie de igualdad medidas en unidades distintas (personas por km², intersecciones por km², un conteo de destinos). GHSCI usa la desviación estándar muestral, como `statistics.stdev`.
- Las **densidades** son promedios del vecindario a 1,000 m por la red.
- Se usa el **rango** y no la caminabilidad misma porque la caminabilidad no tiene límites fijos, mientras que el rango siempre va de 0 a 1, de modo que «la mitad» significa lo mismo en todas partes. Los puntos con igual caminabilidad comparten el promedio de sus rangos.
- **30 °C y 50 °C** son límites fijos de la escala de temperatura sentida, no el rango propio de Mexicali: nueve de cada diez puntos de muestra de la ciudad quedan entre 43.8 y 46.0 °C (los percentiles 5 y 95), y toda la ciudad es muy calurosa.
- **Multiplicar** en lugar de sumar significa que la sombra no compensa no tener a dónde caminar: un lugar sin nada al alcance puntúa bajo por fresco que sea.

En la configuración, el peso del calor es `attenuation` y los límites son el `range` de la medida de calor; la base de datos llama `sp_walk_idx_300_tm` a la caminabilidad con calor.

**Práctica.** [`process/subprocesses/_11_neighbourhood_analysis.py:116`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_11_neighbourhood_analysis.py#L116) `compute_nodes_pop_intersect_density()`, [`process/subprocesses/_walkability_variants.py:275`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L275) `compute_variants()`, [`process/subprocesses/_walkability_variants.py:270`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L270) `percentile_rank()`, [`process/subprocesses/_walkability_variants.py:261`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_walkability_variants.py#L261) `rescale()` ([`MX_Mexicali_2025_ULI.yml:909`](../data/MX_Mexicali_2025_ULI.yml#L909)). Los límites con que se reescaló cada medida de calor se registran en el comentario de la tabla `sample_points_walkability`.

<a id="r10"></a>
## R10. Transformaciones: umbrales suaves y escalas escalonadas

**Teoría.** Una distancia entra en el índice a través de una transformación, de modo que estar más cerca cuenta, pero cada vez menos una vez pasado un umbral. La mayoría de las distancias usan un *umbral suave*; unas pocas, una *escala escalonada* publicada.

```python
# El umbral es la distancia a la que el acceso cuenta la mitad, por ejemplo 300 m.
umbral = 300

# La pendiente (k en la configuración) fija qué tan bruscamente cae el acceso alrededor del umbral; cuanto mayor, más se parece a un corte de sí o no.
pendiente = 5

# Un punto sin destino encontrado dentro de la distancia buscada puntúa 0.
if distancia_punto is None:
    puntuación_de_acceso = 0

# Si no, la puntuación sigue una curva en forma de S (logística): cerca de 1 junto al destino, 0.5 en el umbral y casi 0 al doble del umbral.
else:
    puntuación_de_acceso = 1 / (1 + math.exp(pendiente * (distancia_punto - umbral) / umbral))


# Una escala escalonada puntúa una distancia según el primer escalón dentro del cual queda; lo que esté más lejos, o no se encuentre, recibe la puntuación «más allá».
def puntuación_escalonada(distancia_punto, escalones, más_allá):
    for distancia_escalón, puntuación_escalón in escalones:   # escalones: [[metros, puntuación], ...], del más cercano al más lejano
        if distancia_punto is not None and distancia_punto <= distancia_escalón:
            return puntuación_escalón
    return más_allá
```

Por ejemplo, con un umbral de 300 m, 150 m vale 0.92, 300 m vale 0.50 y 450 m vale 0.08; junto al destino la puntuación es 0.993, y a 600 m, 0.007. Un umbral suave necesita, por tanto, distancias buscadas hasta al menos el doble del umbral, y GHSCI advierte si no fue así. Por eso las distancias a pie se buscan hasta 1,500 m (cinco veces 300 m) y las estaciones de policía hasta 45 km.

**Práctica.** [`process/subprocesses/_composite_index.py:1590`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1590) `soft_threshold()`, [`process/subprocesses/_composite_index.py:474`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L474) `stepped_score()`, [`process/subprocesses/_composite_index.py:1637`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1637) `prepare()`. La `transform` de cada indicador está en [`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019).

<a id="r11"></a>
## R11. Normalización: metas fijas (el Índice Ajustado de Mazziotta–Pareto)

**Teoría.** Los indicadores vienen en unidades distintas (una puntuación de acceso de 0 a 1, un porcentaje, una distancia en metros). Antes de combinarlos, cada uno se lleva a una escala común de *puntuaciones*, medidas contra dos valores fijos llamados *metas*: un piso (por ejemplo, ninguna escuela al alcance) y un objetivo (una a la puerta). Las metas se fijan para cada indicador en la configuración, no se toman de los valores propios de Mexicali, de modo que Mexicali, Condesa y cada área se puntúan en una misma escala, sin región de referencia. El valor de cada indicador en un punto de muestra se usa después de su transformación (R10), cuando la tiene.

```python
# Cada indicador tiene una meta baja y una alta, fijadas en la configuración: 0 y 1 para una puntuación de acceso, por ejemplo.
meta_baja, meta_alta = metas[indicador]

# Mantener el valor dentro de sus metas: pasar del objetivo no suma nada más, y quedar bajo el piso no resta nada más.
valor = min(max(valor, meta_baja), meta_alta)

# Donde mayor es mejor, la puntuación va de 70 en la meta baja a 130 en la alta.
if polaridad == 'positive':
    puntuación = 70 + 60 * (valor - meta_baja) / (meta_alta - meta_baja)

# Donde menor es mejor (la longitud de vialidades principales a menos de 300 m, por ejemplo), la escala se invierte: 130 en la meta baja, 70 en la alta.
else:
    puntuación = 130 - 60 * (valor - meta_baja) / (meta_alta - meta_baja)
```

Así, la puntuación de todo indicador queda entre 70 y 130: 70 en la meta peor, 130 en la mejor y 100 en su punto medio (la *referencia* del indicador). Es la escala en que calculan Mazziotta y Pareto, porque la agregación que sigue divide entre la media, que debe quedar lejos de 0. Las puntuaciones se reportan de 0 a 100 (R12), donde 0 es el piso y 100 el objetivo.

**Las metas** ([`MX_Mexicali_2025_ULI.yml:1019`](../data/MX_Mexicali_2025_ULI.yml#L1019); [Anexo C](C_goalposts.md)) son provisionales, en espera de la confirmación del equipo:

| Indicadores | Meta baja → alta | Fundamento |
|---|---|---|
| Acceso dentro de un umbral (puntuaciones de acceso suave, R10), acceso o lejanía dentro de una banda (R3), diversidad (R4) | 0 → 1 | nada al alcance → a la puerta; ningún tipo presente → todos |
| Espacios azules naturales | 60 → 100 | la escala escalonada del proyecto (R10) |
| Exposición, sensibilidad y capacidad de adaptación del GUHVI | 0 → 100 | la escala propia del subíndice |
| Vegetación (NDVI) | 0 → 0.3 | criterio: suelo desnudo o sellado → vegetación moderada, un objetivo alcanzable para una ciudad árida |
| Vialidad principal a menos de 300 m (menor es mejor) | 0 → 4 km | criterio: ninguna → cerca del percentil 95 de la región de estudio |
| Perímetro de manzana (menor es mejor) | 400 m → 2 km | criterio: una manzana de 100 m → una supermanzana |
| Caminabilidad con calor (un rango, R9) | 0 → 1 | la escala propia del rango |

Dos tipos de indicador siguen siendo relativos a Mexicali por construcción: los tres subíndices GUHVI, escalados entre el valor más bajo y el más alto de la ciudad, y la caminabilidad, que es un rango dentro de la ciudad. La variante `uli_plain` (R12) puntúa dos indicadores de otro modo que el índice publicado, cada uno contra metas propias. La caminabilidad sin atenuación por calor es una suma de tres puntuaciones estándar, y sus metas son −6 y 6, dos desviaciones estándar a cada lado de la media en cada una de las tres. El confort térmico diurno, que solo puntúa esta variante, tiene metas de 30 y 50 °C (menor es mejor), los límites que usa la atenuación de la caminabilidad por calor.

**El archivo de parámetros** registra las metas de cada indicador como `min` y `max` y su referencia (`reference`, su punto medio), con los valores más bajo y más alto observados en los puntos de muestra (`inf`, `sup`) como comparación. Los ajustes del índice son `scale: '0-100'`, que implica `reference: midpoint` y `clip: true` (mantener los valores dentro de las metas).

**Puntuaciones anteriores.** Hasta el 1 de diciembre de 2026 el índice era relativo: cada indicador puntuaba 100 en el promedio de la región de estudio y se movía 60 puntos a lo largo del rango de valores observado en Mexicali, y las puntuaciones se reportaban como puntos por encima o por debajo de ese promedio. Esas puntuaciones situaban cada área dentro de Mexicali; las metas fijas sitúan cada área frente a los mismos objetivos, de modo que una puntuación significa lo mismo en cualquier lugar o año. Las áreas conservan casi el mismo orden: en los resultados de septiembre, la correlación de rangos entre ambas es de 0.99 en manzanas y lotes.

**Valores atípicos.** El ULI de 2019 limitaba los valores extremos a no más de 3 desviaciones estándar de la media (Higgs et al. 2019), porque las puntuaciones estándar (R9) no tienen límites. Aquí no hace falta: mantener los valores dentro de las metas acota toda puntuación (`outliers: none`).

Un indicador que no varía se descarta con una advertencia. Si mayor o menor es mejor (su *polaridad*) se configura o se infiere del nombre de la variable.

**Práctica.** [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:285`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L285) `infer_polarity()`. Las metas usadas se escriben en `MX_Mexicali_2025_ULI_composite_<índice>_parameters.yml`, publicado con este manual ([`data/`](../data/)) y tabulado en el [Anexo C](C_goalposts.md), con su fundamento en [`data/uli_100_goalposts_proposed.csv`](../data/uli_100_goalposts_proposed.csv). Ahí se registran también la asimetría, la curtosis y la proporción de empates de cada indicador (`distribution`).

<a id="r12"></a>
## R12. Agregación: dominios, indicadores compartidos e índice

**Teoría.** El índice combina puntuaciones con la fórmula de Mazziotta–Pareto: la media de las puntuaciones, menos una penalización que crece con su desigualdad. Así, ir bien en algunos componentes no compensa del todo ir mal en otros. En lo que sigue aparecen tres términos: *peso*, *parte* y *peso efectivo*. Solo el primero viene del método publicado, y vale 1 en todo el índice:

| | Higgs et al. (2019) | Mazziotta y Pareto (2022) | Este índice |
|---|---|---|---|
| Estructura | 7 indicadores en un solo conjunto | cualquiera | indicadores → 6 dominios → índice, con la misma fórmula en cada nivel |
| Fórmula | media − varianza ÷ media, de puntuaciones estándar | media − dispersión × coeficiente de variación, ambas ponderadas | la misma que Mazziotta y Pareto |
| **Peso** (`weight`) | ninguno (todos iguales) | un peso por componente | **1 para todo indicador y todo dominio**: con pesos iguales la agregación se reduce exactamente a la fórmula de 2019 (la normalización difiere, R11) |
| **Parte** (`share`) | – | – | propia, no está en ninguna de las dos fuentes: un indicador que la hoja de variables ubica en varios dominios cuenta ½ en cada uno de dos, ⅓ en cada uno de tres |
| **Peso efectivo** | – | – | una consecuencia, no un ajuste: la parte del nivel medio del índice que resulta para cada indicador |

Hacen falta tres términos estadísticos:

- La **puntuación media** es el promedio ponderado de las puntuaciones que se combinan.
- La **dispersión** es su desviación estándar ponderada: qué tan lejos de su media quedan, por lo común, las puntuaciones (R9).
- El **coeficiente de variación** es la dispersión como proporción de la media, de modo que 0.1 significa que las puntuaciones suelen diferir de su media en una décima parte de ella.

```python
# La fórmula de Mazziotta–Pareto combina puntuaciones en una sola, y cada puntuación cuenta según su peso.
def mazziotta_pareto(puntuaciones, pesos):

    # Reescalar los pesos para que sumen 1, de modo que la media de abajo sea un promedio ponderado.
    peso_total = sum(pesos[nombre] for nombre in puntuaciones)
    peso_relativo = {nombre: pesos[nombre] / peso_total for nombre in puntuaciones}

    # La puntuación media es el promedio ponderado de las puntuaciones.
    puntuación_media = sum(peso_relativo[nombre] * puntuaciones[nombre] for nombre in puntuaciones)

    # La dispersión es la desviación estándar ponderada de las puntuaciones alrededor de esa media.
    dispersión = math.sqrt(sum(peso_relativo[nombre] * (puntuaciones[nombre] - puntuación_media) ** 2
                               for nombre in puntuaciones))

    # El coeficiente de variación es la dispersión como proporción de la media.
    coeficiente_de_variación = dispersión / puntuación_media

    # La penalización por desequilibrio crece con el cuadrado de la dispersión, así que las puntuaciones muy desiguales pierden mucho más.
    penalización = dispersión * coeficiente_de_variación

    # La puntuación combinada es la media menos la penalización.
    return puntuación_media - penalización


# En un dominio, cada indicador cuenta según su peso (1) por su parte (1, o ½ o ⅓ si cuenta en dos o tres dominios).
puntuación_dominio = {
    dominio: mazziotta_pareto(
        {i: puntuación_indicador[i] for i in miembros[dominio]},
        {i: peso[i] * parte[i][dominio] for i in miembros[dominio]})
    for dominio in dominios_puntuados}

# El índice combina de la misma forma los seis dominios puntuados, cada uno con un peso de dominio de 1.
puntuación_índice = mazziotta_pareto(puntuación_dominio, {dominio: 1 for dominio in dominios_puntuados})

# Toda puntuación, sea de un indicador, de un dominio o del índice, se reporta de 0 a 100: 70 pasa a ser 0, y 130, 100.
puntuación_reportada = (puntuación_índice - 70) / 0.6

# Una penalización es la diferencia entre una puntuación media y una puntuación, así que se divide entre 0.6 pero no se desplaza en 70. Así la puntuación reportada sigue siendo la media reportada menos la penalización reportada.
penalización_reportada = penalización_índice / 0.6
```

El peso × parte de un indicador es 1 en un solo dominio, y ½ en cada uno de dos, de modo que en total un indicador compartido no cuenta más que uno de un solo dominio. Un punto se puntúa solo donde todos los indicadores de un dominio y todos los dominios tienen valor (`min_valid`: todos).

**Calcular directamente de 0 a 100.** El paso de reporte reetiqueta la escala de 70 a 130 y no cambia nada más. El mismo resultado se obtiene directamente de puntuaciones de 0 a 100, dadas su media ponderada y su dispersión:

```python
# La penalización en 0–100 es la penalización de 70–130, reetiquetada a la escala de 0 a 100.
penalización = 0.6 * dispersión ** 2 / (70 + 0.6 * puntuación_media)

# La puntuación es la media menos esa penalización.
puntuación_0_100 = puntuación_media - penalización
```

- **No use la fórmula de 70 a 130, media − dispersión² ÷ media, directamente sobre puntuaciones de 0 a 100.** No es el mismo cálculo, y con puntuaciones bajas su penalización se vuelve enorme.
- **Límites.** Con los valores dentro de las metas, la puntuación queda entre 0 y 100, porque el cuadrado de la dispersión puede ser a lo sumo media × (100 − media). Vale 100 solo cuando todos los insumos valen 100, y 0 solo cuando todos valen 0. Es igual a la media cuando los insumos están equilibrados (sin dispersión).

Los dominios cuentan por igual, así que un indicador de un dominio con pocos miembros cuenta más en el índice que uno de un dominio concurrido. El **peso efectivo** de un indicador es su parte del nivel medio del índice:

```python
# El peso efectivo de un indicador suma, sobre cada dominio en que está, su peso relativo ahí por el peso relativo de ese dominio en el índice.
peso_efectivo[i] = sum(
    (peso_dominio[dominio] / sum(peso_dominio.values()))
    * (peso[i] * parte[i][dominio]
       / sum(peso[j] * parte[j][dominio] for j in miembros[dominio]))
    for dominio in dominios_de[i])
```

En Mexicali van de 1.7% a 6.2%. Los pesos efectivos describen solo el nivel medio: la penalización depende de los valores.

**Pesos personalizados en el tablero.** El panel de ajustes multiplica estos pesos para cualquier dominio y cualquier indicador, en nueve pasos de 0 (se deja de lado) a 4: 0, ⅓, ½, ⅔, 1, 1½, 2, 3 y 4. El multiplicador de un indicador escala por igual cada una de sus partes. En el navegador el índice se recalcula entonces con la misma fórmula, pero a partir de las puntuaciones promedio de los indicadores de cada área (el *índice de los promedios*). Las puntuaciones publicadas, en cambio, son el *promedio de los índices* de los puntos de muestra del área ([R13](#r13)). Incluso con pesos iguales los dos difieren un poco, porque promediar sobre un área empareja parte del desequilibrio que la penalización vería. En los resultados de diciembre, en la escala de 0 a 100, el índice de los promedios es mayor en una mediana de 0.8 puntos en manzanas y de 0.0 en lotes de Condesa, y sube a 2.1 en AGEB. Por eso el tablero presenta una puntuación ponderada como exploratoria. [R15](#r15) la convierte en un recálculo exacto por construcción.

**Práctica.** [`process/subprocesses/_composite_index.py:2009`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2009) `mpi_aggregate()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`, [`process/subprocesses/_composite_index.py:891`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L891) `share_of()`, [`process/subprocesses/_composite_index.py:1165`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1165) `effective_weights()`; en el tablero, `ampi()` en `dashboard/js/uli.js`.

**Variantes.** `uli_plain` sustituye la caminabilidad atenuada por la caminabilidad sola y activa el confort térmico como indicador del entorno medioambiental, con las metas dadas en R11 ([`process/subprocesses/_composite_index.py:965`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L965) `expand_variants()`).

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
## R14. Metas fijas y recálculo de un escenario

Como las metas son fijas (R11), todas las puntuaciones están en la misma escala: un escenario puntuado contra ellas se compara directamente con la línea base, y un cambio en un lugar no mueve la puntuación de ningún otro. Para recalcular un punto de muestra después de un cambio, por ejemplo un parque nuevo, una calle sombreada o una escuela nueva:

```python
# Leer del archivo de parámetros las metas, polaridades, pesos y partes.
parámetros = yaml.safe_load(open('MX_Mexicali_2025_ULI_composite_uli_parameters.yml'))
indicadores = parámetros['indicators']


# Puntuar un indicador a partir del nuevo valor medido en el punto, contra sus metas (R10, R11), en la escala de 70 a 130.
def puntuación_indicador(indicador, valor_medido):
    ajustes = indicadores[indicador]

    # Aplicar la transformación del indicador (R10): un umbral suave, una escala escalonada o ninguna.
    valor = transformar(ajustes['transform'], valor_medido)

    # Mantener el valor dentro de las metas.
    valor = min(max(valor, ajustes['min']), ajustes['max'])

    # Situarlo entre las metas, de 70 a 130, invertido donde menor es mejor.
    posición = 60 * (valor - ajustes['min']) / (ajustes['max'] - ajustes['min'])
    return 70 + posición if ajustes['polarity'] == 'positive' else 130 - posición


# Puntuar todos los indicadores en el punto.
puntuaciones = {i: puntuación_indicador(i, medido[i]) for i in indicadores}

# Combinar los indicadores de cada dominio con R12, cada uno según su peso por su parte en ese dominio.
puntuación_dominio = {
    dominio: mazziotta_pareto(
        {i: puntuaciones[i] for i in indicadores if dominio in indicadores[i]['domains']},
        {i: indicadores[i]['weight'] * indicadores[i]['domains'][dominio]
         for i in indicadores if dominio in indicadores[i]['domains']})
    for dominio in parámetros['domains']}

# Combinar los dominios con R12 y sus pesos, y reportar de 0 a 100.
uli = (mazziotta_pareto(puntuación_dominio, parámetros['domains']) - 70) / 0.6
```

`mazziotta_pareto()` es la función dada en [R12](#r12); `transformar()` aplica el umbral suave o la escala escalonada de [R10](#r10).

Después se promedia a las áreas como en R13. Una comprobación útil de una nueva implementación: volver a puntuar los valores medidos de la línea base contra estas metas debería reproducir el `sp_index_uli` publicado (este manual no ha hecho esa comprobación, que requiere las tablas de puntos de muestra de la base de datos). GHSCI lo hace con `r.composite_index()`. Si se le pasa un archivo de parámetros como `goalposts=`, mantiene las metas tal como se registraron, aunque la configuración las cambie después ([`process/subprocesses/_composite_index.py:1948`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1948) `load_goalposts()`). Cambiar las metas cambia todas las puntuaciones, así que, una vez confirmadas por el equipo, conviene publicarlas y conservarlas.

Qué cambia en cada caso:

- **Un destino** (comercio, escuela, parada): recalcule sus distancias (R2), los conteos de diversidad (R4) y el puntaje de vida cotidiana de la caminabilidad (R9) a su alrededor.
- **Sombra, vegetación o materiales:** el UTCI y el NDVI vinculados de las áreas afectadas (R7), y luego la atenuación de la caminabilidad (R9).
- **Calles o cruces:** la red y, por tanto, toda distancia cerca del cambio (R2), la densidad de intersecciones (R9) y, para la bicicleta, el LTS (R6).
- **Nuevos residentes:** la densidad de población (R9) y los pesos de población en las áreas (R13).

Para recalcular áreas pequeñas con pesos del usuario, como lo requiere una herramienta interactiva de planeación, véase [R15](#r15).

<a id="r15"></a>
## R15. Recálculo de áreas pequeñas con pesos del usuario

*Para la herramienta de Reimagina Urbano, que recalcula manzanas y lotes con pesos elegidos por el usuario. Las metas (R11) son provisionales hasta que el equipo las confirme. Una nota para los financiadores expone el razonamiento de la escala de 0 a 100: [`docs/notes/uli_0_100_scale_and_weights_en.md`](../../notes/uli_0_100_scale_and_weights_en.md) (en inglés).*

**Teoría.** El índice publicado puntúa los puntos de muestra y los promedia a las áreas (R11–R13). Una herramienta de planeación necesita, en cambio, volver a puntuar rápidamente una manzana o un lote a partir de los promedios de esa área, con los pesos de dominio del propio usuario. Como las metas son fijas, puede hacerlo: los pasos son los de R11 y R12, con dos diferencias, señaladas abajo. Aquí `valor` es el valor promedio de un indicador en un área.

```python
# Paso 1 (R11). Mantener el valor promedio del área dentro de las metas y puntuarlo de 70 a 130, invirtiendo la escala donde menor es mejor.
valor = min(max(valor, meta_baja), meta_alta)
posición = 60 * (valor - meta_baja) / (meta_alta - meta_baja)
puntuación = 70 + posición if polaridad == 'positive' else 130 - posición

# Paso 2 (R12). Combinar las puntuaciones de los indicadores de cada dominio, cada uno según su peso por su parte.
puntuación_dominio = mazziotta_pareto(puntuaciones_del_dominio, peso_por_parte)

# Paso 3 (R12, con la primera diferencia). Combinar las puntuaciones de los dominios con los pesos de dominio del usuario, 1 si no los cambia.
puntuación_índice = mazziotta_pareto(puntuación_dominio, peso_de_dominio_del_usuario)

# Paso 4 (R12). Reportar toda puntuación, sea de un indicador, de un dominio o del índice, de 0 a 100: 70 pasa a ser 0, y 130, 100.
puntuación_reportada = (puntuación - 70) / 0.6
```

La segunda diferencia es que el área se puntúa a partir de sus promedios (el *índice de los promedios*), mientras que la puntuación publicada promedia los índices de sus puntos de muestra (R13).

**Los pesos del usuario** se aplican solo a los seis dominios, como los controles deslizantes del AARP Livability Index se aplican a sus categorías:

- Solo importan sus proporciones, y 0 retira un dominio.
- Entran tanto en la media como en la dispersión, así que un dominio débil con menos peso también suma menos a la penalización (Mazziotta y Pareto 2022).
- Los pesos de los indicadores se mantienen en 1 × parte, para que el índice conserve su significado mientras el usuario expresa sus prioridades.
- El valor por omisión, con dominios iguales, es el índice publicado; un resultado ponderado es la visión propia del usuario.

**Áreas pequeñas y regiones.**

- **Un área pequeña** (manzana o lote) se puntúa a partir de los promedios de sus indicadores *tal como se puntúan*. Por ejemplo, se usa el acceso promedio con umbral suave a una escuela ([R10](#r10)), no la distancia promedio a ella. El paso 1 es una función lineal del valor dentro de las metas, así que estos promedios dan exactamente la puntuación promedio del área en cada indicador.
- **Un área mayor** (AGEB, fraccionamiento, Condesa, Mexicali) es la media ponderada por población de las puntuaciones de sus áreas pequeñas ([R13](#r13)).
- **¿Por qué no puntuar directamente los promedios de toda una región?** Promediar sobre un área grande empareja sus desequilibrios antes de que la penalización los vea. En los resultados de septiembre eso favorece a Mexicali en 4.3 puntos y a Condesa en 1.9.
- **Un escenario** cambia los promedios de un área y repite los pasos 1 a 4. Las metas son fijas, así que ninguna otra área se mueve, y la línea base se puntúa de la misma manera.
- **Sensibilidad.** Variar cada una de las tres metas fijadas por criterio (R11) mueve la puntuación de la región de estudio a lo sumo 1.2 puntos; duplicar o retirar el peso de un dominio la mueve hasta unos 4.

**Ejemplo resuelto: una manzana mediana** (`0200200010184042`; pesos de dominio iguales). Seguridad y protección, a partir de sus indicadores:

| Indicador | Promedio del área | Meta baja → alta | Mejor si es | Puntuación (0–100) | Parte |
|---|---|---|---|---|---|
| Vialidad principal a menos de 300 m | 1,983 m | 0 → 4,000 | menor | 50.4 | ½ |
| Perímetro de manzana | 547 m | 400 → 2,000 | menor | 90.8 | ⅓ |
| Estación de policía a menos de 2 km (suave) | 0.909 | 0 → 1 | mayor | 90.9 | ⅓ |
| Estación de bomberos a menos de 3 km (suave) | 0.961 | 0 → 1 | mayor | 96.1 | ⅓ |
| Alimentos a menos de 1.5 km en bicicleta de bajo estrés (suave) | 0.940 | 0 → 1 | mayor | 94.0 | ⅓ |

Todo peso vale 1, así que cada indicador cuenta según su parte. La puntuación media es 81.3 y la dispersión (desviación estándar ponderada), 19.0, así que la penalización es 0.6 × 19.0² ÷ (70 + 0.6 × 81.3) = 1.8 y el dominio puntúa **79.5**. El índice, a partir de los seis dominios:

| Dominio | Puntuación media | Dispersión | Penalización | Puntuación |
|---|---|---|---|---|
| Entorno medioambiental | 23.8 | 18.5 | 2.4 | 21.4 |
| Ambiente construido | 49.6 | 38.6 | 9.0 | 40.6 |
| Desarrollo económico | 53.1 | 43.7 | 11.3 | 41.8 |
| Movilidad y transporte | 53.1 | 40.0 | 9.4 | 43.7 |
| Seguridad y protección | 81.3 | 19.0 | 1.8 | 79.5 |
| Infraestructura social | 36.8 | 29.4 | 5.6 | 31.2 |
| **Índice** (pesos iguales) | 43.0 | 18.0 | 2.0 | **41.0** |
| **Índice** (seguridad × 2) | 48.2 | 21.0 | 2.7 | **45.6** |

En la escala relativa anterior (R11), esta manzana puntuaba +1.0: un punto por encima del promedio de la región de estudio.

**Una implementación de referencia:**

```python
# Paso 1: puntuar un indicador de 0 a 100 a partir del valor promedio de un área y las dos metas del indicador.
def puntuación_indicador(valor, meta_baja, meta_alta, polaridad):

    # Mantener el valor dentro de las metas.
    valor = min(max(valor, meta_baja), meta_alta)

    # Situarlo entre las metas, 0 en la baja y 100 en la alta.
    puntuación = 100 * (valor - meta_baja) / (meta_alta - meta_baja)

    # Donde menor es mejor, invertir la escala.
    return puntuación if polaridad == 'positive' else 100 - puntuación


# Pasos 2 a 4: combinar puntuaciones de 0 a 100 con la fórmula de Mazziotta–Pareto, reetiquetada a 0–100.
def mazziotta_pareto_100(puntuaciones, pesos):

    # Dejar fuera lo que tenga peso 0 y reescalar los demás pesos para que sumen 1.
    peso_total = sum(peso for peso in pesos.values() if peso > 0)
    peso_relativo = {nombre: peso / peso_total
                     for nombre, peso in pesos.items() if peso > 0}

    # La puntuación media es el promedio ponderado de las puntuaciones.
    puntuación_media = sum(peso_relativo[nombre] * puntuaciones[nombre] for nombre in peso_relativo)

    # La dispersión al cuadrado es el promedio ponderado de la distancia al cuadrado de las puntuaciones a su media.
    dispersión_al_cuadrado = sum(peso_relativo[nombre] * (puntuaciones[nombre] - puntuación_media) ** 2
                                 for nombre in peso_relativo)

    # La puntuación es la media menos la penalización por desequilibrio.
    return puntuación_media - 0.6 * dispersión_al_cuadrado / (70 + 0.6 * puntuación_media)


# El índice completo de un área, con pesos opcionales del usuario para los dominios.
def uli_100(promedio_del_área, metas, parámetros, pesos_de_dominio=None):
    """promedio_del_área: {indicador: valor promedio del área};
    metas: {indicador: (meta baja, meta alta)};
    parámetros: el archivo de parámetros (polaridad, y partes en 'domains')."""
    indicadores = parámetros['indicators']

    # Puntuar todos los indicadores.
    puntuaciones = {i: puntuación_indicador(promedio_del_área[i], *metas[i], indicadores[i]['polarity'])
                    for i in indicadores}

    # Combinar los indicadores de cada dominio, cada uno según su peso por su parte en ese dominio.
    puntuación_dominio = {
        dominio: mazziotta_pareto_100(
            {i: puntuaciones[i] for i in indicadores if dominio in indicadores[i]['domains']},
            {i: indicadores[i]['weight'] * indicadores[i]['domains'][dominio]
             for i in indicadores if dominio in indicadores[i]['domains']})
        for dominio in parámetros['domains']}

    # Combinar los dominios con los pesos del usuario, 1 para todo dominio sin peso dado.
    pesos = {dominio: (pesos_de_dominio or {}).get(dominio, 1.0) for dominio in puntuación_dominio}
    return mazziotta_pareto_100(puntuación_dominio, pesos), puntuación_dominio
```

**Cómo comprobar una implementación.** [`data/uli_100_test_vectors.csv`](../data/uli_100_test_vectors.csv) contiene ocho áreas: Mexicali, Condesa, y las manzanas y los lotes de Condesa en los percentiles 10, 50 y 90. Para cada una da:

- el promedio del área de cada indicador (`x__<id>`) y su puntuación de 0 a 100 (`s100__<id>`);
- la puntuación de cada dominio (`<dominio>_100`) y el índice (`uli_100`);
- el índice con cada dominio duplicado (`_x2`) y retirado (`_off`).

Una implementación debería reproducirlos salvo redondeo. Las dos filas de región puntúan los promedios propios de cada región, para comprobar la fórmula. Recalculadas así a partir de los resultados de septiembre, como medias ponderadas por población de sus áreas pequeñas, Mexicali y Condesa puntúan 41.6 y 19.7. Las puntuaciones publicadas, promediadas desde los puntos de muestra (R13), son 41.4 para Mexicali y 19.7 para Condesa, así que los dos métodos coinciden con una diferencia de 0.2 puntos o menos.

**Práctica.** En el tablero, `ampi()` en `dashboard/js/uli.js`. El prototipo [`build/manual/scale_0_100.py`](../../../build/manual/scale_0_100.py) recupera los promedios de cada área a partir de sus puntuaciones publicadas de septiembre (de forma exacta en la malla de 100 m) y los vuelve a puntuar como se indica arriba; reproduce `ampi()` del tablero con seis decimales. GHSCI puntúa el índice publicado de la misma forma en los puntos de muestra, pues la configuración fija `scale: '0-100'` y da `goalposts` a cada indicador (R11): [`process/subprocesses/_composite_index.py:1735`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1735) `resolve_parameters()`, [`process/subprocesses/_composite_index.py:1982`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L1982) `normalise()`, [`process/subprocesses/_composite_index.py:2045`](https://github.com/healthysustainablecities/global-indicators/blob/01a8c2a518736200121bc23b5db7554f727d6c23/process/subprocesses/_composite_index.py#L2045) `score()`. Puntuadas por GHSCI, las ocho áreas de prueba coinciden con los valores de prueba con una diferencia menor a 0.00003 (`build/_work/scale_0_100/check_ghsci_scale.py`).
