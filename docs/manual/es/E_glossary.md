# Anexo E. Glosario

| Término | Inglés | Definición |
|---|---|---|
| AGEB | AGEB | Área geoestadística básica del INEGI; mediana de 36 ha en Mexicali. |
| AMPI | AMPI (Adjusted Mazziotta–Pareto Index) | Índice ajustado de Mazziotta–Pareto: método de índice compuesto que reescala cada indicador contra metas y penaliza el desequilibrio entre componentes (Mazziotta y Pareto 2018) ([R11](03_recipes.md#r11)). |
| CFC | CFC | Centro para el Futuro de las Ciudades (Tecnológico de Monterrey); fuente de los límites, lotes y geometrías actualizadas de las manzanas de Condesa. |
| Censura | Censoring | Las distancias se buscan solo hasta la banda mayor (1,500 m a pie); un punto sin nada a esa distancia no tiene distancia ni acceso. |
| DENUE | DENUE | Directorio Estadístico Nacional de Unidades Económicas del INEGI: establecimientos con códigos de actividad SCIAN. |
| Dominio | Domain | Uno de los ocho dominios del Marco Adaptado de Entornos Urbanos Vivibles; seis se puntúan. |
| Enfoque | Lens | La mirada del marco sobre un indicador: calidad, proximidad, diversidad, accesibilidad o presencia. |
| Fraccionamiento | Subdivision | Desarrollo habitacional, a menudo cerrado; Condesa tiene 40. |
| GUHVI | GUHVI | Índice Global de Vulnerabilidad Urbana al Calor (Turner et al. 2025): exposición, sensibilidad y capacidad de adaptación. |
| Índice de los promedios | Index of averages | El índice calculado a partir de las puntuaciones promedio de los indicadores de un área, como lo hacen los pesos personalizados del tablero y el recálculo por área pequeña; la puntuación publicada es, en cambio, el promedio de los índices de sus puntos de muestra ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
| IMIP | IMIP | Instituto municipal de planeación de Mexicali; fuente de la capa de equipamiento (paradas de transporte público, estaciones de policía y bomberos), entregada a través del CFC. |
| LPUGS | LPUGS (large public urban green space) | Gran espacio verde público urbano: espacio público abierto ≥ 1 ha con NDVI ≥ 0.2. |
| LTS | LTS (level of traffic stress) | Nivel de estrés del tráfico para la bicicleta, de 1 (todas las edades) a 4 (el más estresante) ([R6](03_recipes.md#r6)). |
| Manzana | Block | Manzana censal; mediana de 0.71 ha en Mexicali. |
| Medida central | Core measure | La agrupación de subvariables de la hoja de variables (`group`), por ejemplo «Acceso a servicios esenciales cotidianos». |
| Metas | Goalposts | Ref., Mín. y Máx. contra las que se reescala un indicador; las metas congeladas hacen comparables los escenarios ([R14](03_recipes.md#r14)). Las metas fijas (un piso y una meta) dan una escala de 0 a 100 sin región de referencia ([R15](03_recipes.md#r15)). |
| Parte | Share | Recurso propio de este índice, que no está en Higgs et al. (2019) ni en Mazziotta y Pareto: un indicador que cuenta en `k` dominios cuenta `1/k` en cada uno, de modo que cuenta una sola vez en total ([R12](03_recipes.md#r12)). |
| Penalización | Penalty | `S · cv`, que se resta de la media de un compuesto para que un buen desempeño en un componente no compense del todo uno malo en otro. |
| Peso | Weight | El peso de un componente en la media y la desviación estándar ponderadas de Mazziotta y Pareto (2022). Vale 1 para todo indicador y dominio del índice publicado, que por eso reproduce la fórmula sin ponderar de 2019. El tablero y R15 permiten al usuario cambiar los pesos de los dominios ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
| Peso efectivo | Effective weight | La parte de un indicador en el nivel medio del índice, tras las partes por dominio y los pesos de los dominios ([R12](03_recipes.md#r12)). |
| Punto de muestra | Sample point | Lugar cada 30 m a lo largo de la red peatonal (y uno por lote de Condesa) en el que se calculan los indicadores ([R1](03_recipes.md#r1)). |
| Referencia (Ref.) | Reference | El promedio de un indicador en la región de estudio sobre todos los puntos de muestra; vale 0. |
| Región de estudio | Study region | El área urbana de Mexicali junto con el desarrollo Condesa. |
| SCIAN | NAICS | Sistema de Clasificación Industrial de América del Norte. |
| Umbral suave | Soft threshold | Transformación logística de una distancia, 0.5 en el umbral ([R10](03_recipes.md#r10)). |
| UTCI | UTCI | Índice Universal de Clima Térmico (°C): temperatura percibida a partir de la temperatura del aire, la temperatura radiante, la humedad y el viento. |
