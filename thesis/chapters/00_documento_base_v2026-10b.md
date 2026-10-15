---
title: "Modelos predictivos del desplazamiento interno asociado a shocks climáticos y emergencias"
subtitle: "El caso de Somalia"
author: "Jerson A. Achicanoy"
lang: es-ES
toc-title: "Índice"
---

# Resumen {.unnumbered}

**Introducción.** Somalia combina sequías recurrentes, inundaciones ribereñas y más de tres décadas de conflicto armado. Los sistemas de acción anticipatoria del país necesitan saber con antelación dónde aumentará el desplazamiento, pero la evidencia sobre cuánto se puede anticipar, y con qué información, sigue siendo escasa y rara vez se evalúa fuera de muestra.

**Objetivos.** Evaluar hasta qué punto, y bajo qué condiciones, la información sobre clima, conflicto y vulnerabilidad disponible en el momento de predecir mejora la anticipación del desplazamiento interno por distrito de origen, frente a referencias simples y con un esquema de validación fijado de antemano.

**Metodología.** La variable respuesta es el desplazamiento reportado por distrito de origen y mes en la red de monitoreo de ACNUR (PRMN, hoy PSMN), 2016–2026. Antes de modelar se estudia el proceso de observación: cobertura intencional, ausencia de ceros registrados, revisiones y cambios de huella. La tarea se define con origen al inicio del mes, datos de desplazamiento disponibles hasta dos meses antes y un horizonte principal de dos meses. Se valida con origen móvil en 2018–2023, una evaluación confirmatoria en 2024–2026 y una réplica prospectiva desde septiembre de 2026.

**Resultados preliminares.** Dos instrumentos humanitarios que miden llegadas en los mismos distritos y meses concuerdan poco (Spearman 0,23; n = 313). La cobertura de la red se redujo en 2024–2026, sobre todo en el noroeste. El 1 % de las celdas distrito-mes concentra el 44 % de las personas desplazadas. Las referencias predictivas, ya congeladas, no anticipan los picos: su error se duplica en los meses de inicio de pico.

**Discusión.** Los resultados hasta ahora se refieren a la medición y al nivel que deben superar los modelos con predictores. La capacidad predictiva incremental de clima, conflicto y vulnerabilidad se evaluará tras congelar el pre-registro.

**Palabras clave:** desplazamiento interno; acción anticipatoria; predicción probabilística; validación fuera de muestra; Somalia.

# Abstract {.unnumbered}

Somalia faces recurrent droughts, riverine floods and protracted armed conflict. Anticipatory action systems need to know in advance where displacement will rise, yet evidence on how far displacement can be anticipated, and with which information, remains scarce and is rarely tested out of sample. This thesis assesses to what extent, and under which conditions, climate, conflict and vulnerability information available at the time of prediction improves forecasts of internal displacement by district of origin, compared with simple reference models and under a validation design fixed in advance. The outcome is displacement reported by district of origin and month in UNHCR's Protection and Return Monitoring Network (now PSMN), 2016–2026. The observation process is studied before modelling. Preliminary results show low agreement between two humanitarian instruments (Spearman 0.23), a reduced monitoring footprint in 2024–2026, extreme concentration of displacement in few district-months, and frozen reference models that fail to anticipate surges.

**Keywords:** internal displacement; anticipatory action; probabilistic forecasting; out-of-sample validation; Somalia.

# 1. Introducción

Cuando una sequía o una inundación golpea a poblaciones que ya viven al límite, la decisión de abandonar el hogar rara vez obedece a una sola causa. Los medios de vida se deterioran, los mercados se encarecen y la inseguridad limita las opciones disponibles. Saber dónde y cuándo aumentará el desplazamiento tiene consecuencias prácticas inmediatas: permite planificar la asistencia antes de que las personas lleguen a los asentamientos y, en el mejor de los casos, proteger sus medios de vida para que no tengan que irse (Black et al., 2011).

La escala del problema justifica el esfuerzo. Los escenarios del Banco Mundial estiman que, sin una acción climática y de desarrollo temprana, hasta 216 millones de personas podrían desplazarse dentro de sus propios países hacia 2050 por impactos climáticos de evolución lenta (Clement et al., 2021; Rigaud et al., 2018). Son escenarios, no pronósticos, pero ilustran por qué la anticipación del desplazamiento interno se ha convertido en una prioridad operativa.

Somalia es un caso especialmente exigente. Al final del Deyr de 2023, las inundaciones asociadas a El Niño habían afectado a unos 2,48 millones de personas y desplazado a 1,2 millones, según cifras de la autoridad nacional de gestión de desastres (SoDMA) recogidas por OCHA (OCHA, 2023). Pocos meses antes, el país salía de una sequía de varias temporadas consecutivas. En los registros de la red de monitoreo de ACNUR, la sequía figura como motivo de cerca de 1,18 millones de los 1,81 millones de desplazamientos registrados en 2022[^prmn2022].

[^prmn2022]: Cálculo propio a partir de la exportación del tablero PSMN de ACNUR (descarga del 3 de octubre de 2026), agregando las llegadas por año y motivo. Son desplazamientos *registrados* por una red de monitoreo con cobertura intencional, no una estimación de la población desplazada (véase el capítulo 5).

Esta tesis no persigue el modelo de mayor rendimiento. Su propósito es producir evidencia reproducible sobre cuánto mejora la anticipación del desplazamiento cuando se añade información de clima, conflicto y vulnerabilidad. Esa mejora se mide frente a referencias simples, con datos que habrían estado disponibles en el momento de predecir y con un esquema de evaluación fijado antes de mirar los resultados. La utilidad operacional para la acción anticipatoria se trata como una cuestión distinta: un modelo con capacidad predictiva no es, por sí mismo, un sistema de alerta temprana.

## 1.1 Del pronóstico a la acción

La acción anticipatoria descansa en una cadena explícita: **capacidad predictiva → umbral de decisión → alerta → acción** (Coughlan de Perez et al., 2015). Cada eslabón tiene requisitos propios. Un pronóstico útil debe llegar con tiempo suficiente para actuar, expresar su incertidumbre de forma calibrada y permitir fijar umbrales cuyo coste de falsas alarmas y de eventos perdidos sea aceptable para quien decide. En Somalia, el marco nacional de acción anticipatoria ante sequía activa la preparación unos tres meses antes y la activación aproximadamente un mes antes del periodo de impacto[^marcoaa]. Ese calendario condiciona el horizonte de predicción que tiene sentido evaluar.

[^marcoaa]: Según el *National Drought Anticipatory Action Framework for Somalia* (SoDMA y socios, noviembre de 2025), consultado como borrador de trabajo. Se citará en su versión publicada cuando esté disponible.

## 1.2 Por qué la medición es parte del problema

Los datos de desplazamiento en contextos frágiles no son una fotografía neutral del fenómeno. Provienen de redes de monitoreo con cobertura intencional, cuya huella cambia con el acceso y la financiación. Registran llegadas, no ausencias, y se revisan a posteriori. Si ese proceso de observación se ignora, un modelo puede parecer preciso cuando en realidad solo aprende dónde había monitores. Por eso esta tesis dedica un bloque completo a caracterizar la medición antes de modelar, y trata sus consecuencias como resultados en sí mismos.

## 1.3 Estructura del documento

El capítulo 2 justifica la investigación y resume sus aportaciones. El capítulo 3 presenta el marco teórico y el estado del arte sobre Somalia. El capítulo 4 formula objetivos, preguntas e hipótesis. El capítulo 5 describe las fuentes de datos y su proceso de observación, y el capítulo 6, la metodología. El capítulo 7 recoge los resultados de la fase de desarrollo; el capítulo 8, las interpretaciones fijadas de antemano y una discusión preliminar; y el capítulo 9, las conclusiones provisionales y las líneas siguientes. El capítulo 10 resume el plan de difusión. Los anexos documentan las decisiones metodológicas y los cambios respecto a la versión anterior de este documento.

# 2. Justificación y contribución

La literatura cuantitativa sobre desplazamiento en Somalia ha crecido de forma notable en los últimos años. Existen estudios que estiman efectos de la meteorología y el conflicto sobre el desplazamiento (Thalheimer et al., 2023), que modelan su dinámica de corto plazo con métodos bayesianos (Zens y Thalheimer, 2025) y que analizan sus patrones de red (Oh et al., 2024). Otros exploran factores de riesgo con modelos de panel (Ali et al., 2026; Yuen et al., 2022) o reconstruyen la población por distrito incorporando los flujos de desplazamiento (Ouchtar et al., 2025). Varios de ellos se apoyan en series de desplazamiento registradas por redes de monitoreo humanitario.

Tres vacíos motivan esta tesis:

1. **La medición rara vez se trata como objeto de estudio.** Thalheimer y Oh (2023) proponen un inventario cualitativo para valorar los datos de desplazamiento, pero no se ha encontrado una comparación cuantitativa entre instrumentos que miden llegadas en los mismos distritos y meses[^busqueda].
2. **La evaluación predictiva fuera de muestra con referencias explícitas es escasa.** Zens y Thalheimer (2025) comparan su modelo con referencias estándar, pero se centran en el conflicto. No se ha encontrado una evaluación multi-amenaza con horizonte fijado, corte de información realista y referencias congeladas antes de ajustar modelos.
3. **La conexión con las decisiones operativas suele ser implícita.** Los marcos de acción anticipatoria de Somalia reconocen el desplazamiento como una consecuencia que se busca evitar, pero sus umbrales se calibran con pocos eventos y sin una verificación formal frente a series de desplazamiento.

[^busqueda]: Búsqueda en OpenAlex del 5 de octubre de 2026 (cinco cadenas de búsqueda; 2.021 registros únicos; cribado por título y resumen). OpenAlex no sustituye a Scopus o Web of Science, y la búsqueda no cubre la literatura gris. Antes de afirmar novedad en un manuscrito se repetirá en esas bases y se revisará la metodología de IDMC.

Las aportaciones previstas son, por tanto, de tres tipos. **Metodológica:** un diseño de evaluación predictiva que integra el proceso de observación (regla de ceros, cobertura, latencia) en la definición de la tarea. **Empírica:** evidencia sobre la concordancia entre instrumentos y sobre la capacidad predictiva incremental de cada familia de información. **Operacional:** un análisis de las condiciones en que esos pronósticos podrían informar umbrales de acción anticipatoria, sin confundir capacidad predictiva con utilidad operativa.

# 3. Marco teórico y estado del arte

## 3.1 Movilidad humana en emergencias

El desplazamiento forzado y la migración como estrategia de adaptación coexisten en los mismos territorios. La diferencia importa para modelar: la migración adaptativa responde a presiones de largo plazo, mientras que el desplazamiento agudo responde a señales de corto plazo, umbrales y efectos no lineales. Las teorías clásicas ofrecen un punto de partida útil. El modelo de factores de expulsión y atracción (Lee, 1966) y la nueva economía de la migración laboral, que entiende la movilidad como una estrategia de diversificación del hogar (Massey et al., 1993), ayudan a ordenar los determinantes. Sin embargo, suponen información y libertad de movimiento que rara vez existen en una crisis.

El proyecto Foresight del Gobierno británico desplazó el debate al mostrar que el cambio ambiental actúa sobre la migración a través de factores económicos, políticos, sociales y demográficos, y que algunas de las poblaciones más expuestas pueden quedar atrapadas sin capacidad de moverse (Black et al., 2011). La evidencia empírica temprana ya mostraba que la sequía puede alterar la composición y la duración de los movimientos más que su volumen total (Findley, 1994). Revisiones recientes insisten en que el vínculo entre clima y movilidad depende del contexto, de los mecanismos y de quién puede moverse (Garip y Reed, 2025).

## 3.2 Shocks de aparición súbita y de evolución lenta

Las inundaciones producen desplazamientos abruptos y localizados; la sequía erosiona los medios de vida durante meses antes de que las personas se desplacen. Momeni et al. (2024) construyen indicadores climáticos por distrito a partir de teledetección y concluyen que ambos tipos de evento afectan de forma distinta a la sociedad, y que la respuesta depende de la urgencia del impacto y, sobre todo, de las capacidades de las personas. Esta diferencia tiene una consecuencia directa para el diseño: la resolución mensual encaja con la anticipación de la sequía, pero es demasiado gruesa para las inundaciones, cuya ventana de anticipación se mide en días o semanas.

## 3.3 Clima, conflicto y desplazamiento en Somalia

En Somalia no es posible separar limpiamente el desplazamiento climático del desplazamiento por conflicto. Con datos desagregados de desplazamiento por motivo para todas las subregiones del país en 2016–2018, Thalheimer et al. (2023) estiman efectos grandes y no lineales de las anomalías de temperatura y precipitación sobre el desplazamiento, junto con efectos del conflicto, y encuentran poca evidencia de que el desplazamiento retroalimente el conflicto. Blair (2026) concluye que factores comunes moldean el desplazamiento por conflicto y por clima, con flujos desde zonas más violentas, pobres y vulnerables hacia zonas más seguras y resilientes. Con un panel distrito-mes de 2016 a 2023, Ali et al. (2026) analizan la relación del desplazamiento con el conflicto, la sequía (índice CDI), la inseguridad alimentaria y el precio del agua mediante regresiones binomiales negativas con efectos aleatorios de distrito.

Estos trabajos son explicativos o de estimación de efectos. Ninguno de ellos plantea la pregunta que guía esta tesis: cuánto de esa información, disponible en el momento de decidir, mejora la anticipación del desplazamiento frente a lo que ya dice la propia serie histórica.

## 3.4 Aprendizaje automático y predicción de la movilidad

Los métodos de aprendizaje automático permiten representar relaciones no lineales e interacciones. Sin embargo, su ventaja no está garantizada cuando los datos son escasos, dependientes y no estacionarios. A escala global, modelos de tipo gravitatorio con formas cerradas describen bien la movilidad humana (Cabanas-Tirapu et al., 2025), lo que recuerda que la complejidad debe justificarse frente a alternativas simples. En el caso de Somalia, Zens y Thalheimer (2025) muestran que un modelo bayesiano de panel supera a referencias estándar en un ejercicio de pronóstico del desplazamiento por conflicto. A escala nacional, Mohamed et al. (2025) relacionan precipitación, temperatura y emisiones con la migración neta de 1990 a 2020 mediante un modelo ARDL. Encuentran que la lluvia favorable reduce las presiones migratorias y que la temperatura no tiene efecto significativo, aunque su variable, la migración neta nacional anual, mide un fenómeno distinto del desplazamiento interno subnacional.

## 3.5 La medición del desplazamiento

Ouchtar et al. (2025) reconstruyen la población somalí por distrito y advierten que suponer que los desplazados permanecen indefinidamente en su destino produce estimaciones poco realistas. Thalheimer y Oh (2023) muestran que la evidencia que ofrecen los datos de desplazamiento difiere de lo que describen cualitativamente los informes. Ambas observaciones apuntan a lo mismo: antes de predecir el desplazamiento hay que entender cómo se mide.

# 4. Objetivos, preguntas e hipótesis

## 4.1 Objetivo general

Evaluar hasta qué punto, y bajo qué condiciones, la información sobre clima, conflicto y vulnerabilidad disponible en el momento de predecir mejora la anticipación del desplazamiento interno por distrito de origen en Somalia, frente a referencias simples y con un esquema de validación fijado de antemano. Además, analizar en qué condiciones esos pronósticos podrían apoyar la acción anticipatoria.

## 4.2 Objetivos específicos

1. **O1. Medición.** Caracterizar el proceso de observación de los instrumentos de desplazamiento disponibles y su concordancia, y derivar sus consecuencias para el modelado.
2. **O2. Datos.** Construir un panel reproducible por distrito y mes que vincule la variable respuesta con predictores de clima, conflicto y vulnerabilidad, documentando la fecha real de disponibilidad de cada variable.
3. **O3. Modelos.** Evaluar una escalera de modelos de complejidad proporcional a los datos y medir la capacidad predictiva incremental de cada familia de información frente a referencias congeladas.
4. **O4. Evaluación orientada a la decisión.** Evaluar el desempeño con métricas fijadas de antemano, tanto para el nivel típico de desplazamiento como para la anticipación de picos, con incertidumbre cuantificada.
5. **O5. Interpretación.** Describir qué información contribuye a la predicción, sin interpretarlo como causalidad, y separar el error del modelo del sesgo de observación.
6. **O6. Acción anticipatoria.** Analizar bajo qué condiciones de horizonte, incertidumbre y costes de error los pronósticos podrían informar umbrales de decisión, incluida la verificación de los umbrales oficiales frente al desplazamiento observado.

## 4.3 Preguntas e hipótesis

**PI1.** ¿Qué familias de información aportan capacidad predictiva incremental respecto a referencias basadas en la propia serie de desplazamiento?

> *H1 (confirmatoria).* Con un horizonte de dos meses, un modelo con información de clima, conflicto y vulnerabilidad reduce el error absoluto en escala logarítmica frente a la referencia basada en el historial del desplazamiento (B3, sección 6.7) y, solo si lo anterior se cumple, mejora la probabilidad pronosticada de pico (puntuación de Brier) frente a la media histórica del distrito (B2). Ambas mejoras se exigen con intervalos de confianza del 95 % por encima de cero en la evaluación 2024–2026.

**PI2.** ¿Difiere la capacidad predictiva entre meses de flujo de fondo y meses de inicio de pico, y entre amenazas de evolución lenta y de aparición súbita?

> *H2 (secundaria).* La mejora sobre las referencias se concentra en los meses de inicio de pico ligados a la sequía; para las inundaciones, la resolución mensual limita la anticipación.

**PI3.** ¿Cómo condicionan el proceso de observación y la concordancia entre instrumentos la capacidad predictiva estimada?

> *H3 (descriptiva).* La regla elegida para distinguir ceros de datos faltantes y la cobertura de la red cambian de forma material la serie observada y las métricas de desempeño.

**PI4.** ¿En qué condiciones podrían los pronósticos informar umbrales de acción anticipatoria?

> *H4 (exploratoria).* Los umbrales oficiales, calibrados con pocos eventos, muestran tasas de falsas alarmas y de eventos perdidos que solo pueden conocerse al verificarlos sobre series completas.

# 5. Datos y proceso de observación

## 5.1 Instrumentos de desplazamiento

La auditoría de los datos disponibles mostró que no existe una serie única de desplazamiento en Somalia, sino varios instrumentos que miden conceptos distintos (tabla 1).

: Tabla 1. Instrumentos de desplazamiento disponibles para Somalia.

| Instrumento | Qué mide | Periodo | Observaciones |
|---|---|---|---|
| OIM DTM, Mobility Tracking | Stock de población desplazada por distrito | 2016–2017 | Cobertura creciente entre rondas |
| OIM DTM, Flow Monitoring | Personas en tránsito en puntos de control | 2017–2018 | No mide desplazamiento por distrito |
| OIM DTM, Baseline 2 | Stock por asentamiento | 2020–2024 | Levantamiento escalonado; asentamientos inaccesibles |
| OIM DTM, ETT | Llegadas semanales con causa principal | 2022–2023 (Bay y Gedo); nacional desde oct-2023 | Cobertura intencional y cambiante |
| ACNUR PRMN/PSMN | Flujos semanales por distrito de salida y de llegada, y motivo | ene-2016 a ago-2026 | Serie más larga; cobertura estable en 2018–2023 y menor desde 2024 |

Ninguno de estos instrumentos puede concatenarse con otro sin demostrar antes que miden lo mismo. La comparación cuantitativa entre la red de ACNUR y el ETT se presenta en el capítulo 7.

## 5.2 La red de monitoreo de ACNUR (PRMN/PSMN)

La red de monitoreo de protección y retorno de ACNUR, hoy *Protection and Solutions Monitoring Network* (PSMN), registra flujos de desplazamiento por semana, distrito de salida, distrito de llegada y motivo. La exportación del tablero público (3 de octubre de 2026) cubre de enero de 2016 a agosto de 2026: 128 meses sin interrupciones y 260.253 registros[^licencia].

[^licencia]: Dato público de ACNUR. Se usa con atribución, bajo los mismos términos que la versión publicada en HDX (CC BY). El 5 de octubre de 2026 se envió una consulta a ACNUR Somalia sobre la metodología del cambio de PRMN a PSMN, la cobertura de 2024–2025 y el diccionario de datos.

Cuatro rasgos del proceso de observación condicionan todo el diseño:

- **Cobertura intencional.** La red registra a personas que llegan a puntos monitoreados. El origen se observa *a través* de la red de llegada: quien se desplaza hacia un distrito sin monitores no queda registrado.
- **Ausencia de ceros.** Un distrito-mes sin registro puede significar que nadie se desplazó o que nadie fue registrado.
- **Cambio de huella.** Entre 2018 y 2023 hubo, de media, 51,4 distritos de llegada activos al mes; en 2024–2026, 42,2 (figura 1).
- **Revisiones.** Frente a la versión publicada en HDX (hasta agosto de 2023), las cifras de 2016 bajan un 26 % en la exportación actual; desde 2017 las diferencias son de un 2 % o menos.

![Figura 1. Cobertura mensual de la red de monitoreo de ACNUR, 2016–2026. Elaboración propia con la exportación del tablero PSMN.](fig/fig1_cobertura.png)

## 5.3 Predictores

Los predictores se organizan en familias, cada una con su fuente y su fecha real de publicación (tabla 2). La regla común es que cada variable entra con el último dato *publicado* antes del momento de predecir, no con el último dato *de referencia*.

: Tabla 2. Familias de predictores y disponibilidad en el momento de predecir.

| Familia | Indicadores | Fuente | Disponible hasta | Estado |
|---|---|---|---|---|
| Clima observado | SPI-1, 3 y 6; anomalías de vegetación, humedad del suelo y temperatura máxima | CHIRPS (Funk et al., 2015); MODIS; ERA5-Land (Muñoz-Sabater et al., 2021) | t−2 (CHIRPS, medida); t−1 (resto, por verificar) | CHIRPS construido; resto pendiente |
| Clima pronosticado | ENSO (ONI) e IOD (DMI); pronóstico estacional emitido | NOAA | Última publicación | Índices descargados |
| Conflicto | Eventos y víctimas por tipo, en el distrito y sus vecinos | ACLED (Raleigh et al., 2010) | t−1, sin versión en tiempo real | Construido (2015 a mar-2026) |
| Vulnerabilidad | Fase IPC, precios, precio del agua, admisiones por desnutrición | IPC, FSNAU, WFP | Según fecha de publicación | Pendiente |
| Hidrología (exploratoria) | Nivel de los ríos Juba y Shabelle | SWALIM | Días | Pendiente |

Dos detalles merecen mención. La fecha de publicación de los archivos mensuales de CHIRPS muestra que salen entre 9 y 26 días después de terminar el mes. Por eso, al inicio del mes t, el mes anterior aún no existe y la lluvia entra solo hasta t−2. ACLED, por su parte, solo está disponible como una versión revisada: la mediana de modificación de los eventos es de 1.199 días después del evento. Su aporte se tratará como una cota optimista[^acled].

[^acled]: Todo modelo con información de conflicto se comparará con su versión sin ella. La diferencia se interpreta como el límite superior de lo que aportaría ACLED en tiempo real.

Las unidades espaciales son los 74 distritos de los límites administrativos oficiales de OCHA (COD-AB, versión 3, enero de 2025), con los subdistritos de Banadir agrupados en uno solo, como hace la red de ACNUR. A ellos se suman Badhan y Dhahar, distritos más recientes que la red registra pero que no tienen polígono propio en COD-AB. En total son 76 unidades[^badhan].

[^badhan]: Badhan y Dhahar heredan, de forma provisional, el clima y el conflicto del distrito de COD-AB que contiene su localidad. La asignación está pendiente de verificación.

# 6. Metodología

## 6.1 Diseño general

Es un estudio de caso predictivo, longitudinal y por distrito, organizado en dos bloques que comparten datos. El primero estudia la medición y no hace predicciones; da lugar a un primer artículo. El segundo evalúa la capacidad predictiva incremental bajo un protocolo pre-registrado. Cada decisión metodológica se documenta en un registro de decisiones fechado (anexo A) y se fija antes de observar los resultados que podría afectar (Nosek et al., 2018).

## 6.2 Variable respuesta

La variable respuesta es el número de personas desplazadas *reportadas* por distrito de origen y mes en la red de ACNUR. Se eligió el lado de origen por tres razones. Es lo que la acción anticipatoria pretende evitar: que las personas tengan que irse. Es el lado más denso de la serie: en 2018–2023, el 88,5 % de las celdas distrito-mes de origen tiene registro, frente al 66,9 % del lado de llegada. Y no depende de que el distrito tenga monitores propios.

## 6.3 Ceros, datos faltantes y conjunto de distritos

Para separar los ceros plausibles de los meses no observados se define una *exposición de detección* para cada distrito de origen *o* y mes *t*:

*E*(o, t) = Σ~d~ *w*(o, d) · *A*(d, t)

donde *w*(o, d) es la proporción de las salidas de *o* que llegaron al distrito *d* en 2018–2023 (pesos congelados), y *A*(d, t) indica si *d* tuvo algún registro de llegada en los meses t−2 a t, es decir, solo información pasada. Una celda vacía se trata como **cero** si *E*(o, t) ≥ 0,8 y como **dato faltante** en caso contrario. El umbral se fijó antes de cualquier análisis predictivo; 0,6 y 0,9 se reportan como sensibilidad.

El conjunto principal (S2) lo forman los 52 distritos con al menos un 80 % de meses bien observados en 2018–2023. Se definió solo con el periodo de desarrollo, para no usar información del periodo de prueba al elegir distritos. Como sensibilidad se reportan los 76 distritos con la máscara de cobertura y los 32 que también son estables en 2024–2026.

## 6.4 Tarea predictiva

: Tabla 3. Definición de la tarea predictiva.

| Elemento | Definición |
|---|---|
| Momento de predicción | Primer día del mes t |
| Desplazamiento disponible | Hasta el mes t−2 (latencia de publicación de dos meses; sensibilidad con tres) |
| Horizonte principal | h = 2, es decir, el mes t+1. Secundarios: h = 1 y 3. Exploratorios: 4 a 6 |
| Objetivo principal | Personas desplazadas por distrito de origen y mes |
| Objetivo secundario | Pico: superar el percentil 90 del propio distrito (2018–2023). Inicio de pico: superar cinco veces la mediana de los seis meses conocidos, con un mínimo de 100 personas |

El horizonte principal da un mes de antelación sobre el mes pronosticado, en línea con la ventana de activación ante sequía. Con un único horizonte confirmatorio se evitan comparaciones múltiples.

## 6.5 Validación

El esquema evita las particiones aleatorias, que sobreestiman el desempeño cuando los datos tienen dependencia temporal y espacial (Bergmeir y Benítez, 2012; Roberts et al., 2017; Tashman, 2000):

- **V1, desarrollo.** Origen móvil con ventana creciente: entrenamiento desde 2018 y orígenes mensuales de 2020 a 2023. Solo se evalúan meses objetivo hasta diciembre de 2023. Aquí se eligen la especificación y los hiperparámetros.
- **V2, evaluación confirmatoria.** Orígenes de enero de 2024 a agosto de 2026, con la especificación congelada. Este periodo se inspeccionó antes solo de forma descriptiva (cobertura y totales), sin relacionarlo con predictores; se declara así.
- **V3, réplica prospectiva.** Meses publicados después de congelar el pre-registro, desde septiembre de 2026 y durante al menos doce meses. Es la única muestra que nadie ha visto todavía[^v3].

[^v3]: El índice ONI de julio a septiembre de 2026 es de +2,16, un episodio fuerte de El Niño (NOAA CPC, consulta del 12 de octubre de 2026). La réplica prospectiva caerá, por tanto, en un año climáticamente atípico, lo que se tendrá en cuenta al interpretarla.

La incertidumbre se estima con *bootstrap* por bloques que remuestrea distritos y años.

## 6.6 Distribución predictiva y métricas

El diagnóstico del periodo de desarrollo (sección 7.3) mostró un proceso de flujo de fondo interrumpido por picos asociados a shocks comunes, con colas pesadas y gran heterogeneidad entre distritos. Por eso todos los modelos comparten la misma capa de distribución predictiva sobre *z* = log(1 + *y*):

*z* ∼ *t*~ν~(μ; *s*~o~ · exp(β · log *v*~o,t~))

donde μ es la localización que aporta cada modelo, *s*~o~ es una escala propia de cada distrito y *v*~o,t~ es la volatilidad de los doce meses anteriores. Los grados de libertad ν se estiman por máxima verosimilitud. La escala se ajusta con residuos fuera de muestra, para no sobreestimar la confianza del modelo. Como todos los modelos comparten esta capa, cualquier mejora frente a las referencias procede de la información de los predictores y no de una mejor calibración.

Las métricas se evalúan en orden jerárquico (Gneiting y Raftery, 2007; Hyndman y Koehler, 2006):

1. **Principal 1:** error absoluto medio en escala log1p, con la mediana predictiva como punto, expresado como habilidad frente a B3.
2. **Principal 2**, que solo se examina si la primera es positiva: puntuación de Brier (Brier, 1950) del evento pico, como habilidad frente a B2.

Como métricas secundarias se reportan la puntuación de Brier del inicio de pico, el CRPS en escala log y ponderado hacia la cola, la cobertura de intervalos y el histograma PIT (Gneiting et al., 2007). Todas se presentan por régimen y por episodio.

## 6.7 Referencias y escalera de modelos

Las referencias son cuatro:

- **B0, persistencia:** repite el último valor conocido.
- **B1, media estacional:** promedio del mismo mes calendario en años anteriores.
- **B2, media del distrito:** promedio histórico del distrito.
- **B3, modelo lineal:** usa el historial de desplazamiento y la estacionalidad, con efectos de distrito y de mes.

Quedaron **congeladas** el 5 de octubre de 2026, antes de evaluar nada en 2024–2026. Para cada métrica principal se usa como comparador la referencia más exigente en desarrollo: B3 para el error absoluto y B2 para la puntuación de Brier.

Los modelos con predictores siguen una escalera de complejidad proporcional a unas 3.700 celdas dependientes:

- **M1:** lineal sobre z, con un indicador por proceso climático.
- **M2:** jerárquico, con pendientes que varían por zona de medios de vida.
- **M3:** *gradient boosting* (LightGBM) sobre z con la capa de escala común.

No se contemplan aprendizaje profundo ni modelos de regímenes latentes como modelo principal: no hay datos que los justifiquen y absorberían lo que la tesis quiere atribuir a los predictores. Solo la especificación con mejor desempeño en V1 se evalúa como confirmatoria en V2. La ablación por familias de predictores se reporta como análisis secundario. La importancia de variables (Lundberg y Lee, 2017) se interpreta como importancia predictiva, no causal.

## 6.8 Reproducibilidad y datos abiertos

Todo el código, la configuración y el registro de decisiones están bajo control de versiones con commits fechados. Cada descarga de datos se identifica con su fecha y su hash SHA-256. Las referencias congeladas tienen una etiqueta propia en el repositorio. La tesis usa únicamente datos abiertos, de acceso público y agregados por distrito, sin información personal ni datos de personas identificables.

# 7. Resultados de la fase de desarrollo

Los resultados de este capítulo se refieren a la medición y a las referencias. Todavía no se ha relacionado ningún predictor con la variable respuesta.

## 7.1 Dos instrumentos, una crisis: concordancia entre la red de ACNUR y el ETT

En los distritos y meses en que ambos instrumentos registran llegadas, la concordancia es baja (tabla 4, figura 2). La correlación de rangos es de 0,23 con el ETT nacional y de 0,31 con el ETT de Bay. En las celdas típicas, la red de ACNUR registra menos llegadas que el ETT: la diferencia media en escala log es de −1,29, equivalente a un factor cercano a 3,6. Aun así, sus totales son un 48 % mayores, porque las diferencias crecen con la magnitud. Si las celdas que solo registra uno de los dos instrumentos se tratan como ceros, la correlación desaparece (−0,003; n = 991).

: Tabla 4. Concordancia entre la red de ACNUR (PRMN/PSMN) y el ETT de la OIM por distrito y mes.

| Comparación | Celdas | n | Spearman | CCC de Lin (log) | Diferencia media log (límites de acuerdo 95 %) | Cociente de totales |
|---|---|---|---|---|---|---|
| ETT nacional, celdas comunes | 34 distritos, 31 meses | 313 | 0,23 | 0,16 | −1,29 (−5,07 a 2,49) | 1,48 |
| ETT nacional, vacías como cero | 40 distritos | 991 | −0,00 | −0,07 | 2,52 (−6,29 a 11,32) | 2,49 |
| ETT Bay, celdas comunes | 4 distritos, 9 meses | 32 | 0,31 | 0,23 | 0,17 (−3,40 a 3,73) | 2,16 |

*Nota.* CCC: coeficiente de concordancia de Lin (1989). Límites de acuerdo según Bland y Altman (1986), sobre la diferencia log(1 + PRMN) − log(1 + DTM).

![Figura 2. Llegadas registradas por los dos instrumentos en el mismo distrito y mes. Elaboración propia.](fig/fig2_concordancia.png)

Los picos tampoco coinciden. El acuerdo en la identificación de meses de pico es bajo (kappa de Cohen de 0,20 para el decil superior; Cohen, 1960), y solo el 30 % de los picos de la red de ACNUR lo son también en el ETT. No hay un desfase temporal sistemático entre ambos. La concordancia varía mucho entre distritos, de −0,20 en Doolow a 0,63 en Luuq (figura 3), y por motivo: sequía 0,29, conflicto 0,21 e inundación 0,15.

![Figura 3. Concordancia por distrito entre la red de ACNUR y el ETT nacional. Elaboración propia.](fig/fig3_concordancia_distrito.png)

Una cifra exploratoria anterior (0,12; 269 celdas) pasó a 0,23 tras corregir la tabla de equivalencias de nombres de distrito y agrupar los subdistritos de Banadir. El cambio se declara en el artículo correspondiente.

## 7.2 Consecuencias del proceso de observación

La regla de ceros cambia la serie de forma material. En el periodo de prueba, tratar todas las celdas vacías como ceros produciría un 24,6 % de ceros. Con la regla de exposición de detección quedan un 12 % de ceros y un 14 % de celdas no observables. La pérdida de cobertura no es homogénea: en el periodo de prueba, Berbera y Gebiley no tienen ningún mes bien observado, y Zeylac, Baki, Lughaye, Hargeysa y Borama tienen entre un 28 % y un 44 %. En el centro del país ocurre algo parecido en Ceelbuur, Xarardheere, Ceeldheer, Tayeeglow, Hobyo y Baraawe. Además, la cobertura cae de forma recurrente en enero de 2023, 2024 y 2025, lo que sugiere un efecto del ciclo anual de recolección.

: Tabla 5. Celdas faltantes y ceros en el conjunto principal (52 distritos).

| Periodo | Celdas faltantes | Celdas con cero |
|---|---|---|
| Desarrollo (2018–2023) | 1,3 % | 7,1 % |
| Prueba (2024–2026) | 12,1 % | 12,2 % |

## 7.3 Un fenómeno de flujo de fondo interrumpido por picos

El desplazamiento registrado está extremadamente concentrado. En el periodo de desarrollo, el 1 % de las celdas distrito-mes reúne el 44 % de las personas desplazadas, y el 5 % reúne el 72 %. Los cambios de un mes al siguiente tienen colas pesadas (curtosis en exceso de 4,1), y en el 22 % de los casos el valor se multiplica o se divide por más de siete. Los picos súbitos, en los que el desplazamiento supera cinco veces la mediana de los seis meses anteriores, aparecen en el 12 % de las celdas. Además, se agrupan en el tiempo: en 41 meses hubo cinco o más distritos con pico a la vez, señal de shocks comunes. Por eso la muestra efectiva para aprender los picos es mucho menor que el número de celdas.

## 7.4 Referencias congeladas: el nivel que deben superar los predictores

: Tabla 6. Desempeño de las referencias en desarrollo (h = 2; 2.416 pronósticos).

| Referencia | Error absoluto (log) | Brier pico | Brier inicio de pico | CRPS (log) | Cobertura del intervalo del 80 % |
|---|---|---|---|---|---|
| B0 Persistencia | 1,68 | 0,151 | 0,155 | 1,28 | 0,73 |
| B1 Media estacional | 1,63 | 0,127 | 0,135 | 1,19 | 0,77 |
| B2 Media del distrito | 1,49 | 0,116 | 0,124 | 1,08 | 0,72 |
| B3 Lineal con historial | 1,46 | 0,122 | 0,131 | 1,12 | 0,75 |

Tres resultados destacan:

- **A dos meses vista, el historial reciente casi no mejora sobre la media del distrito.** B2 y B3 empatan en error absoluto (habilidad de B2 frente a B3: −0,015; IC 95 % −0,045 a 0,011). En las métricas probabilísticas, B2 es mejor (Brier del pico: +0,051; IC 95 % 0,014 a 0,092).
- **Ninguna referencia anticipa los picos.** En los meses de inicio de pico, el error se duplica (figura 4), y la puntuación de Brier del inicio de pico está entre 0,57 y 0,66, porque las referencias asignan a esos meses una probabilidad casi nula.
- **Las referencias subestiman la cola superior.** Ninguna cumplió el criterio de calibración fijado de antemano: cobertura entre 0,75 y 0,85 y ningún decil del PIT por encima de 0,15. En las cuatro, el exceso está en el decil superior (0,14 a 0,18). No es un fallo técnico, sino la consecuencia esperable de no disponer de información sobre los shocks; es precisamente el hueco que los predictores tendrán que cerrar.

![Figura 4. Error de las referencias en meses con y sin inicio de pico (h = 2). Elaboración propia.](fig/fig4_referencias_regimen.png)

# 8. Interpretaciones fijadas de antemano y discusión preliminar

## 8.1 Cómo se interpretarán los resultados

- **Resultado positivo.** El modelo confirmatorio supera a B3 en error absoluto y a B2 en la puntuación de Brier, con intervalos que excluyen la ausencia de mejora. Se interpretaría como capacidad predictiva incremental en las condiciones evaluadas (periodo, distritos y horizonte), no como evidencia causal ni de validez general.
- **Resultado mixto.** Hay mejoras solo en algunos regímenes, amenazas o periodos. Se describirán las condiciones de la mejora sin generalizarla.
- **Resultado negativo.** Ningún modelo supera a las referencias. Es un resultado válido. Se analizará si se debe a la información disponible, al proceso de observación o al horizonte, sin reajustar especificaciones a posteriori.

## 8.2 Lo que ya dicen los datos

Los resultados de la fase de desarrollo tienen implicaciones que van más allá de esta tesis. Si dos instrumentos humanitarios que miden llegadas en el mismo distrito y mes coinciden tan poco, cualquier modelo entrenado con uno de ellos aprende, en parte, las particularidades de ese instrumento. Los estudios que usan estas series como si fueran la realidad del desplazamiento deberían tratar la medición como una fuente de incertidumbre explícita.

La concentración del desplazamiento en pocos distritos y meses también tiene consecuencias. Una métrica promedio puede ocultar que un modelo acierta en los meses tranquilos y falla en los que importan. Por eso la evaluación separa los meses con inicio de pico de los demás.

## 8.3 Limitaciones reconocidas

- **Desplazamiento registrado, no total.** La variable mide el desplazamiento registrado por una red con cobertura intencional, no el desplazamiento total.
- **Conflicto.** No existe una versión en tiempo real de ACLED.
- **Periodo de prueba.** Ya se inspeccionó de forma descriptiva y su cobertura es menor, sobre todo en el noroeste.
- **Acción anticipatoria.** Las activaciones de 2023 y 2024 pueden haber reducido el desplazamiento en los distritos donde se activaron. Se registrarán como anotación al interpretar los errores.

# 9. Conclusiones provisionales y líneas siguientes

A la fecha, la tesis ha cerrado el diseño de la tarea predictiva y ha fijado la variable respuesta, la regla de ceros, el horizonte, la validación, las métricas y las referencias, todo ello antes de relacionar ningún predictor con el desplazamiento. Los resultados de desarrollo muestran que la medición importa tanto como el modelo: dos instrumentos concuerdan poco, la red de observación cambia con el tiempo y el fenómeno se concentra en picos que las referencias no anticipan.

**Impacto social y aplicaciones.** Si la información climática y de conflicto mejora la anticipación de los picos, los resultados podrían informar los umbrales de los marcos de acción anticipatoria de Somalia. En particular, permitirían verificar formalmente los umbrales vigentes, que hoy se calibran con pocos eventos y sin medir sus falsas alarmas. Si no la mejora, la tesis aportará una advertencia igualmente útil sobre los límites de la anticipación con los datos disponibles.

**Siguientes pasos:**

1. Completar los predictores de clima (vegetación, humedad del suelo, temperatura) y vulnerabilidad.
2. Congelar el pre-registro.
3. Ajustar la escalera de modelos en desarrollo.
4. Hacer la evaluación confirmatoria.
5. Iniciar la réplica prospectiva.

# 10. Difusión de los resultados

: Tabla 7. Plan de difusión.

| Producto | Contenido | Estado |
|---|---|---|
| Artículo 1 (autor único) | Comparación de instrumentos de medición del desplazamiento en Somalia e implicaciones para el modelado predictivo | Análisis principal hecho; redacción pendiente |
| Artículo 2 | Capacidad predictiva incremental de clima, conflicto y vulnerabilidad frente a referencias | Diseño cerrado; depende del pre-registro |
| Congresos internacionales (2) | Por definir | Pendiente |
| Repositorio | Código, configuración y registro de decisiones | En curso; se hará público con el primer artículo |

# Referencias {.unnumbered}

::: {custom-style="Bibliography"}

Ali, D. A., Omar, O. M., Abdulle, M. M. y Tuyiragize, R. (2026). The effect of armed conflict, climatic variations, and food insecurity on internally displaced populations in Somalia. *Conflict and Health*. https://doi.org/10.1186/s13031-026-00837-7

Bergmeir, C. y Benítez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. *Information Sciences, 191*, 192–213. https://doi.org/10.1016/j.ins.2011.12.028

Black, R., Bennett, S. R. G., Thomas, S. M. y Beddington, J. R. (2011). Migration as adaptation. *Nature, 478*(7370), 447–449. https://doi.org/10.1038/478477a

Blair, C. W. (2026). Dynamics of internal displacement and conflict in Somalia. *Journal of Ethnic and Migration Studies, 52*(4), 1011–1045. https://doi.org/10.1080/1369183X.2025.2595818

Bland, J. M. y Altman, D. G. (1986). Statistical methods for assessing agreement between two methods of clinical measurement. *The Lancet, 327*(8476), 307–310. https://doi.org/10.1016/S0140-6736(86)90837-8

Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*(1), 1–3. https://doi.org/10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2

Cabanas-Tirapu, O., Danús, L., Moro, E., Sales-Pardo, M. y Guimerà, R. (2025). Human mobility is well described by closed-form gravity-like models learned automatically from data. *Nature Communications, 16*, 1336. https://doi.org/10.1038/s41467-025-56495-5

Clement, V., Rigaud, K. K., de Sherbinin, A., Jones, B., Adamo, S., Schewe, J., Sadiq, N. y Shabahat, E. (2021). *Groundswell part 2: Acting on internal climate migration*. Banco Mundial. http://hdl.handle.net/10986/36248

Cohen, J. (1960). A coefficient of agreement for nominal scales. *Educational and Psychological Measurement, 20*(1), 37–46. https://doi.org/10.1177/001316446002000104

Coughlan de Perez, E., van den Hurk, B., van Aalst, M. K., Jongman, B., Klose, T. y Suarez, P. (2015). Forecast-based financing: An approach for catalyzing humanitarian action based on extreme weather and climate forecasts. *Natural Hazards and Earth System Sciences, 15*(4), 895–904. https://doi.org/10.5194/nhess-15-895-2015

Findley, S. E. (1994). Does drought increase migration? A study of migration from rural Mali during the 1983–1985 drought. *International Migration Review, 28*(3), 539–553. https://doi.org/10.2307/2546820

Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A. y Michaelsen, J. (2015). The climate hazards infrared precipitation with stations: A new environmental record for monitoring extremes. *Scientific Data, 2*, 150066. https://doi.org/10.1038/sdata.2015.66

Garip, F. y Reed, C. A. (2025). Climate change and human mobility: Considering context, mechanisms, and selectivity. *Population and Development Review, 51*(1), 449–489. https://doi.org/10.1111/padr.12716

Gneiting, T., Balabdaoui, F. y Raftery, A. E. (2007). Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society: Series B (Statistical Methodology), 69*(2), 243–268. https://doi.org/10.1111/j.1467-9868.2007.00587.x

Gneiting, T. y Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association, 102*(477), 359–378. https://doi.org/10.1198/016214506000001437

Hyndman, R. J. y Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting, 22*(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001

Lee, E. S. (1966). A theory of migration. *Demography, 3*(1), 47–57. https://doi.org/10.2307/2060063

Lin, L. I.-K. (1989). A concordance correlation coefficient to evaluate reproducibility. *Biometrics, 45*(1), 255–268. https://doi.org/10.2307/2532051

Lundberg, S. M. y Lee, S.-I. (2017). A unified approach to interpreting model predictions. En *Advances in Neural Information Processing Systems 30*. https://arxiv.org/abs/1705.07874

Massey, D. S., Arango, J., Hugo, G., Kouaouci, A., Pellegrino, A. y Taylor, J. E. (1993). Theories of international migration: A review and appraisal. *Population and Development Review, 19*(3), 431–466. https://doi.org/10.2307/2938462

Mohamed, A. A., Omar, I. M., Yusuf Ibey, A. M. y Omar, M. M. (2025). Climate change and migration dynamics in Somalia: A time series analysis of environmental displacement. *Frontiers in Climate, 6*, 1529420. https://doi.org/10.3389/fclim.2024.1529420

Momeni, R., Bircan, T., King, R. y Santos, E. Z. (2024). Deciphering climate-induced displacement in Somalia: A remote sensing perspective. *PLOS ONE, 19*(8), e0304202. https://doi.org/10.1371/journal.pone.0304202

Muñoz-Sabater, J., Dutra, E., Agustí-Panareda, A., Albergel, C., Arduini, G., Balsamo, G., Boussetta, S., Choulga, M., Harrigan, S., Hersbach, H., Martens, B., Miralles, D. G., Piles, M., Rodríguez-Fernández, N. J., Zsoter, E., Buontempo, C. y Thépaut, J.-N. (2021). ERA5-Land: A state-of-the-art global reanalysis dataset for land applications. *Earth System Science Data, 13*(9), 4349–4383. https://doi.org/10.5194/essd-13-4349-2021

Nosek, B. A., Ebersole, C. R., DeHaven, A. C. y Mellor, D. T. (2018). The preregistration revolution. *Proceedings of the National Academy of Sciences, 115*(11), 2600–2606. https://doi.org/10.1073/pnas.1708274114

OCHA. (2023). *Somalia: Floods – Oct 2023* [Página de emergencia en ReliefWeb; actualización del 24 de diciembre de 2023]. https://reliefweb.int/disaster/fl-2023-000190-som

Oh, W. S., Muneepeerakul, R., Rubenstein, D. y Levin, S. (2024). Emergent network patterns of internal displacement in Somalia driven by natural disasters and conflicts. *Global Environmental Change, 84*, 102793. https://doi.org/10.1016/j.gloenvcha.2023.102793

Ouchtar, Y., Ali, D. A., Ahmed, Y. A. y Checchi, F. (2025). Reconstructing Somalia's population: A district level analysis. *PLOS Global Public Health, 5*(9), e0005215. https://doi.org/10.1371/journal.pgph.0005215

Raleigh, C., Linke, A., Hegre, H. y Karlsen, J. (2010). Introducing ACLED: An armed conflict location and event dataset. *Journal of Peace Research, 47*(5), 651–660. https://doi.org/10.1177/0022343310378914

Rigaud, K. K., de Sherbinin, A., Jones, B., Bergmann, J., Clement, V., Ober, K., Schewe, J., Adamo, S., McCusker, B., Heuser, S. y Midgley, A. (2018). *Groundswell: Preparing for internal climate migration*. Banco Mundial. http://hdl.handle.net/10986/29461

Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F. y Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929. https://doi.org/10.1111/ecog.02881

Tashman, L. J. (2000). Out-of-sample tests of forecasting accuracy: An analysis and review. *International Journal of Forecasting, 16*(4), 437–450. https://doi.org/10.1016/S0169-2070(00)00065-0

Thalheimer, L. y Oh, W. S. (2023). An inventory tool to assess displacement data in the context of weather and climate-related events. *Climate Risk Management, 40*, 100509. https://doi.org/10.1016/j.crm.2023.100509

Thalheimer, L., Schwarz, M. P. y Pretis, F. (2023). Large weather and conflict effects on internal displacement in Somalia with little evidence of feedback onto conflict. *Global Environmental Change, 79*, 102641. https://doi.org/10.1016/j.gloenvcha.2023.102641

Yuen, A., Warsame, A. y Checchi, F. (2022). Exploring the temporal patterns and crisis-related risk factors for population displacement in Somalia (2016–2018). *Journal of Migration and Health, 5*, 100095. https://doi.org/10.1016/j.jmh.2022.100095

Zens, G. y Thalheimer, L. (2025). The short-term dynamics of conflict-driven displacement: Bayesian modeling of disaggregated data from Somalia. *The Annals of Applied Statistics, 19*(1), 286–301. https://doi.org/10.1214/24-AOAS1959

:::

## Fuentes de datos {.unnumbered}

ACLED. (2026). *Armed Conflict Location & Event Data* [Extracción para África oriental y austral del 28 de abril de 2026]. https://acleddata.com

ACNUR. (2026). *Protection and Solutions Monitoring Network (PSMN) Somalia* [Exportación del tablero, datos de enero de 2016 a agosto de 2026; descarga del 3 de octubre de 2026]. https://data.unhcr.org/fr/dataviz/440

Climate Hazards Center. (2026). *CHIRPS v2.0, precipitación mensual para África* [Archivos de enero de 1981 a agosto de 2026; consulta del 5 de octubre de 2026]. https://data.chc.ucsb.edu/products/CHIRPS-2.0/

NOAA Climate Prediction Center. (2026). *Oceanic Niño Index (ONI)* [Consulta del 12 de octubre de 2026]. https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt

OCHA. (2025). *Somalia: Subnational administrative boundaries* (COD-AB, versión 3) [Conjunto de datos, CC BY-IGO]. Humanitarian Data Exchange. https://data.humdata.org/dataset/cod-ab-som

OIM. (2016–2026). *Displacement Tracking Matrix (DTM) Somalia: Mobility Tracking, Flow Monitoring, Baseline 2 y Emergency Trends Tracking* [Conjuntos de datos]. https://dtm.iom.int/somalia

# Anexo A. Registro de decisiones metodológicas {.unnumbered}

: Tabla A1. Decisiones metodológicas registradas (octubre de 2026).

| Decisión | Contenido | Fecha |
|---|---|---|
| Variable respuesta | Desplazamiento reportado por distrito de origen y mes en la red de ACNUR; desarrollo 2018–2023, prueba 2024–2026; el ETT como estudio aparte | 5 de octubre de 2026 |
| Ceros y distritos | Regla de exposición de detección (umbral 0,8); conjunto principal de 52 distritos; resolución mensual | 5 de octubre de 2026 |
| Tarea y validación | Origen al inicio del mes, latencia de dos meses, horizonte principal h = 2; validación V1, V2 y V3; métricas jerárquicas | 5 de octubre de 2026 |
| Distribución predictiva | t de Student sobre log1p con escala por distrito y volatilidad; escala ajustada con residuos fuera de muestra | 5 de octubre de 2026 |
| Referencias | B0–B3 congeladas; comparadores: B3 (error absoluto) y B2 (Brier) | 5 de octubre de 2026 |
| Modelos y predictores | Escalera M1–M3; familias de clima, conflicto y vulnerabilidad con disponibilidad temporal; climatologías anteriores a 2018 | 5 y 12 de octubre de 2026 |

# Anexo B. Cambios respecto a la versión del último seguimiento {.unnumbered}

: Tabla B1. Principales cambios del documento.

| Aspecto | Último seguimiento | Octubre de 2026 |
|---|---|---|
| Variable respuesta | Serie DTM mensual por distrito, supuesta homogénea | Red de ACNUR por distrito de origen; los instrumentos DTM no son equivalentes entre sí |
| Medición | No se trataba | Bloque propio: concordancia, cobertura, ceros y revisiones |
| Tamaño muestral | Unas 8.880 observaciones supuestas | 52 distritos × 72 meses en desarrollo, con fuerte dependencia |
| Validación | Por definir | V1, V2 y V3 con horizonte, latencia y métricas fijadas de antemano |
| Modelos | Random Forest, XGBoost, INLA y aprendizaje profundo como opción | Referencias congeladas y escalera M1–M3 con capa de distribución común |
| Referencias bibliográficas | Sin verificar; varias con errores de autoría, año o DOI | Todas verificadas contra Crossref o la fuente original |
