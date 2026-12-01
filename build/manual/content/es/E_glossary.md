# Anexo E. Glosario

| Término | Inglés | Definición |
|---|---|---|
| AGEB | AGEB | Área geoestadística básica del INEGI; mediana de 36 ha en Mexicali. |
| AMPI | AMPI (Adjusted Mazziotta–Pareto Index) | Índice ajustado de Mazziotta–Pareto: método de índice compuesto que reescala cada indicador contra metas y penaliza el desequilibrio entre componentes (Mazziotta y Pareto 2018) ([R11](03_recipes.md#r11)). |
| Censura | Censoring | Las distancias se buscan solo hasta la banda mayor (1,500 m a pie); un punto sin nada a esa distancia no tiene distancia ni acceso. |
| CFC | CFC | Centro para el Futuro de las Ciudades (Tecnológico de Monterrey); fuente de los límites, lotes y geometrías actualizadas de las manzanas de Condesa. |
| Coeficiente de variación | Coefficient of variation | La dispersión de un conjunto de puntuaciones como proporción de su media: 0.1 significa que las puntuaciones suelen diferir de su media en una décima parte de ella ([R12](03_recipes.md#r12)). |
| DENUE | DENUE | Directorio Estadístico Nacional de Unidades Económicas del INEGI: establecimientos con códigos de actividad SCIAN. |
| Desviación estándar | Standard deviation | Qué tan dispersos están los valores alrededor de su promedio: por lo común, unas dos terceras partes de los valores quedan a menos de una desviación estándar de él ([R9](03_recipes.md#r9)). |
| Dispersión | Spread | La desviación estándar ponderada de las puntuaciones que se combinan ([R12](03_recipes.md#r12)). |
| Dominio | Domain | Uno de los ocho dominios del Marco Adaptado de Entornos Urbanos Vivibles; seis se puntúan. |
| Enfoque | Lens | La mirada del marco sobre un indicador: calidad, proximidad, diversidad, accesibilidad o presencia. |
| Entropía normalizada | Normalised entropy | Qué tan parejo se reparten los destinos al alcance entre los subtipos configurados de un conjunto, de 0 (un subtipo o ninguno) a 1 (todos por igual); los indicadores de diversidad ([R4](03_recipes.md#r4)). |
| Fraccionamiento | Subdivision | Desarrollo habitacional, a menudo cerrado; Condesa tiene 40. |
| GUHVI | GUHVI | Índice Global de Vulnerabilidad Urbana al Calor (Turner et al. 2025): exposición, sensibilidad y capacidad de adaptación. |
| IMIP | IMIP | Instituto municipal de planeación de Mexicali; fuente de la capa de equipamiento (paradas de transporte público, estaciones de policía y bomberos), entregada a través del CFC. |
| Incomodidad térmica | Heat discomfort | La temperatura sentida diurna (UTCI) en una escala que vale 0 a 30 °C y 1 a 50 °C, limitada a ese intervalo; reduce la caminabilidad ([R9](03_recipes.md#r9)). |
| Índice de los promedios | Index of averages | El índice calculado a partir de las puntuaciones promedio de los indicadores de un área, como lo hacen los pesos personalizados del tablero y el recálculo por área pequeña; la puntuación publicada es, en cambio, el promedio de los índices de sus puntos de muestra ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
| LPUGS | LPUGS (large public urban green space) | Gran espacio verde público urbano: espacio público abierto ≥ 1 ha con NDVI ≥ 0.2. |
| LTS | LTS (level of traffic stress) | Nivel de estrés del tráfico para la bicicleta, de 1 (todas las edades) a 4 (el más estresante) ([R6](03_recipes.md#r6)). |
| Manzana | Block | Manzana censal; mediana de 0.71 ha en Mexicali. |
| Medida central | Core measure | La agrupación de subvariables de la hoja de variables (`group`), por ejemplo «Acceso a servicios esenciales cotidianos». |
| Metas | Goalposts | Los dos valores fijos, un piso y un objetivo, contra los que se puntúa un indicador: el piso puntúa 0 y el objetivo 100 (al revés donde menor es mejor). Se fijan en la configuración, no se toman de la región de estudio, y ponen toda área, lugar y año en una misma escala; son provisionales hasta que el equipo las confirme ([R11](03_recipes.md#r11), [R14](03_recipes.md#r14)). |
| Parte | Share | Recurso propio de este índice, que no está en Higgs et al. (2019) ni en Mazziotta y Pareto: un indicador que cuenta en varios dominios cuenta ½ en cada uno de dos, ⅓ en cada uno de tres, de modo que cuenta una sola vez en total ([R12](03_recipes.md#r12)). |
| Penalización | Penalty | La dispersión por el coeficiente de variación, que se resta de la puntuación media de un compuesto para que un buen desempeño en un componente no compense del todo uno malo en otro ([R12](03_recipes.md#r12)). |
| Pendiente | Steepness | Qué tan bruscamente cae la puntuación de un umbral suave alrededor del umbral; vale 5 en todos los casos (`k` en la configuración) ([R10](03_recipes.md#r10)). |
| Peso | Weight | El peso de un componente en la media y la desviación estándar ponderadas de Mazziotta y Pareto (2022). Vale 1 para todo indicador y dominio del índice publicado, que por eso reproduce la fórmula sin ponderar de 2019. El tablero y R15 permiten al usuario cambiar los pesos de los dominios ([R12](03_recipes.md#r12), [R15](03_recipes.md#r15)). |
| Peso del calor | Heat weight | Lo máximo que el calor puede quitar al rango de caminabilidad de un punto, 0.5: a 50 °C o más un punto conserva la mitad de su rango (`attenuation` en la configuración) ([R9](03_recipes.md#r9)). |
| Peso efectivo | Effective weight | La parte de un indicador en el nivel medio del índice, tras las partes por dominio y los pesos de los dominios ([R12](03_recipes.md#r12)). |
| Polaridad | Polarity | Si en un indicador son mejores los valores mayores o los menores ([R11](03_recipes.md#r11)). |
| Punto de muestra | Sample point | Lugar cada 30 m a lo largo de la red peatonal (y uno por lote de Condesa) en el que se calculan los indicadores ([R1](03_recipes.md#r1)). |
| Puntuación estándar (puntuación z) | Standard score (z-score) | A cuántas desviaciones estándar por encima (+) o por debajo (−) del promedio de todos los puntos de muestra urbanos está un valor; pone en pie de igualdad medidas en unidades distintas ([R9](03_recipes.md#r9)). |
| Rango (rango percentil) | Rank (percentile rank) | La parte de los puntos de muestra con un valor no mayor que el de este, de apenas más de 0 a 1; la caminabilidad se ordena así antes de que el calor la reduzca ([R9](03_recipes.md#r9)). |
| Rango observado | Observed range | La distancia entre el valor más bajo y el más alto de un indicador en los puntos de muestra de la región de estudio (`inf` y `sup` en el archivo de parámetros) ([R11](03_recipes.md#r11)). |
| Referencia | Reference | El punto medio de las metas de un indicador; vale 50 en la escala reportada (100 en el cálculo). Hasta el 1 de diciembre de 2026 era el promedio de la región de estudio ([R11](03_recipes.md#r11)). |
| Región de estudio | Study region | El área urbana de Mexicali junto con el desarrollo Condesa. |
| SCIAN | NAICS | Sistema de Clasificación Industrial de América del Norte. |
| Umbral suave | Soft threshold | Una curva en forma de S (logística) que convierte una distancia en una puntuación de acceso: cerca de 1 junto al destino, 0.5 en el umbral y casi 0 al doble del umbral ([R10](03_recipes.md#r10)). |
| UTCI | UTCI | Índice Universal de Clima Térmico (°C): temperatura percibida a partir de la temperatura del aire, la temperatura radiante, la humedad y el viento. |
