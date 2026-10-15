---
lang: es-ES
toc-title: "Índice"
---

# Propósito de este informe {.unnumbered}

Este informe resume el trabajo realizado en la tesis desde el último seguimiento. Explica qué se hizo, qué resultados se obtuvieron, qué cambió respecto al plan anterior y por qué. Cada afirmación remite a una evidencia verificable: un documento del proyecto, un resultado numérico o un cambio fechado en el repositorio del código. El objetivo es que la dirección pueda valorar el progreso con criterios objetivos y no solo por su descripción.

Acompaña a la versión de octubre de 2026 del documento de tesis, donde los métodos y los resultados se desarrollan con detalle.

# 1. Resumen

- **La fase de diseño está cerrada.** La variable que se predice, la información permitida en cada momento, el horizonte del pronóstico, el esquema de evaluación, las métricas y los modelos de referencia quedaron fijados y documentados. Todo ello se hizo **antes** de relacionar ningún predictor con el desplazamiento.
- **La variable respuesta cambió por una razón empírica.** La serie de la Organización Internacional para las Migraciones prevista inicialmente no existe como serie homogénea. La tesis usa ahora la red de monitoreo del Alto Comisionado de las Naciones Unidas para los Refugiados (ACNUR), por distrito de origen y mes, de 2016 a 2026.
- **La medición se convirtió en un resultado.** Dos instrumentos humanitarios que miden llegadas en los mismos distritos y meses concuerdan poco (correlación de rangos de 0,23). Este resultado es la base del primer artículo.
- **Se fijó el nivel que deben superar los modelos.** Se evaluaron y congelaron cuatro modelos de referencia sencillos. Ninguno anticipa los picos de desplazamiento: ese es el hueco que la información de clima y conflicto tendrá que cerrar.
- **La bibliografía se verificó entera.** Se corrigieron errores de autoría, año e identificador de la versión anterior, y se retiraron las fuentes que no pudieron comprobarse.
- **Lo que falta** es completar los predictores de vegetación, humedad del suelo, temperatura y vulnerabilidad, congelar el pre-registro y ajustar los modelos.

# 2. Punto de partida: el estado en el último seguimiento

: Tabla 1. Estado de la tesis en el último seguimiento.

| Elemento | Estado en el último seguimiento |
|---|---|
| Variable respuesta | Se suponía una serie mensual por distrito de la Matriz de Seguimiento del Desplazamiento de la Organización Internacional para las Migraciones, homogénea desde 2015 |
| Tamaño de la muestra | Se estimaban unas 8.880 observaciones (74 distritos por unos 120 meses) |
| Datos | Inventario sin auditar; sin documentación de cobertura, fechas de publicación ni licencias |
| Modelos | Lista amplia: bosques aleatorios, XGBoost, modelos bayesianos espaciales y aprendizaje profundo como opción |
| Validación y métricas | Por definir |
| Pre-registro | Borrador sin contenido |
| Bibliografía | Sin verificar; varias referencias con indicios de error |
| Resultados | Ninguno |

# 3. Trabajo realizado

: Tabla 2. Trabajo realizado desde el último seguimiento, por fecha.

| Fecha (2026) | Trabajo | Producto |
|---|---|---|
| 3 de octubre | Auditoría completa de los datos disponibles: instrumentos de la Organización Internacional para las Migraciones, eventos de conflicto del proyecto Armed Conflict Location & Event Data (ACLED) y archivos de lluvia derivados | Informe técnico paso a paso, resumen no técnico y scripts comentados |
| 3 de octubre | Obtención de la serie completa de la red de ACNUR (enero de 2016 a agosto de 2026) y comparación con la versión publicada en el Humanitarian Data Exchange | Datos con fecha de acceso y huella digital (hash) |
| 3 de octubre | Revisión de la normativa de la Universidad Loyola para la tesis como monografía | Documento de requisitos y estado del Documento de Actividades del Doctorando |
| 5 de octubre | Decisión metodológica 1: variable respuesta | Registro de la decisión, con alternativas y consecuencias |
| 5 de octubre | Concordancia entre la red de ACNUR y el seguimiento de emergencias de la Organización Internacional para las Migraciones | Resultados, figuras y plan del primer artículo |
| 5 de octubre | Búsqueda bibliográfica en OpenAlex (2.021 registros) | Registro de búsqueda y 15 trabajos relevantes |
| 5 de octubre | Síntesis de los marcos oficiales de acción anticipatoria en Somalia | Documento de contexto con los umbrales vigentes de sequía e inundación |
| 5 de octubre | Consulta a ACNUR Somalia sobre la metodología, la cobertura y el diccionario de datos | Correo enviado (sin respuesta aún) |
| 5 de octubre | Decisión metodológica 2: regla para distinguir ceros de datos faltantes y conjunto de distritos | Registro de la decisión y base de datos de la variable respuesta |
| 5 de octubre | Decisión metodológica 3: tarea predictiva, evaluación y métricas, con tres enmiendas fechadas | Registro de la decisión y configuración del proyecto |
| 5 de octubre | Evaluación y congelación de cuatro modelos de referencia | Resultados con huella digital y etiqueta fechada en el repositorio |
| 5 de octubre | Decisión metodológica 4: serie de modelos y predictores | Registro de la decisión |
| 5 de octubre | Límites administrativos oficiales, lluvia de 1981 a 2026 y conflicto de 2015 a 2026 por distrito y mes | Series de predictores con fecha de publicación medida |
| 12 de octubre | Ampliación del bloque climático (vegetación, humedad del suelo, temperatura) e índices de El Niño y del océano Índico | Enmienda de la decisión 4 y descarga de los índices |
| 12 de octubre | Verificación de toda la bibliografía y actualización del documento de tesis | Documento de tesis de octubre (Markdown, Word y PDF) |

# 4. Resultados obtenidos

## 4.1 Los instrumentos de desplazamiento no miden lo mismo

Se compararon las llegadas registradas por la red de ACNUR y por el seguimiento de emergencias de la Organización Internacional para las Migraciones en los mismos distritos y meses.

- La correlación de rangos de Spearman es de **0,23** en 313 celdas comunes (34 distritos, 31 meses) y de 0,31 en la región de Bay (32 celdas).
- Si las celdas que registra un solo instrumento se tratan como cero, la correlación desaparece (−0,003; 991 celdas).
- El acuerdo sobre qué meses son picos es bajo: índice kappa de Cohen de 0,20, donde 0 es acuerdo por azar y 1 es acuerdo perfecto.
- La concordancia varía entre distritos, de −0,20 (Doolow) a 0,63 (Luuq).
- En las celdas típicas, la red de ACNUR registra menos personas, pero sus totales son un 48 % mayores, porque las diferencias crecen con la magnitud.

**Implicación.** Un modelo entrenado con uno de estos instrumentos aprende también sus particularidades. La medición debe tratarse como una fuente explícita de incertidumbre.

## 4.2 La red de observación cambia con el tiempo

- La red de ACNUR no registra ceros: un distrito sin registro puede significar que nadie se desplazó o que nadie fue registrado.
- La cobertura media pasó de 51,4 distritos de llegada activos al mes en 2018–2023 a 42,2 en 2024–2026.
- La pérdida se concentra en el noroeste: Berbera y Gebiley no tienen ningún mes bien observado en el periodo de prueba.
- Frente a la versión publicada anteriormente, las cifras de 2016 se revisaron a la baja un 26 %; desde 2017, las diferencias son del 2 % o menos.

## 4.3 El desplazamiento se concentra en picos que llegan a la vez

- El 1 % de las celdas distrito-mes reúne el 44 % de las personas desplazadas en 2018–2023, y el 5 % reúne el 72 %.
- El 12 % de las celdas son picos súbitos (más de cinco veces la mediana de los seis meses anteriores).
- En 41 meses hubo cinco o más distritos en pico al mismo tiempo, lo que indica shocks comunes.

## 4.4 Los modelos de referencia no anticipan los picos

: Tabla 3. Desempeño de los modelos de referencia en el periodo de desarrollo, pronóstico del mes siguiente (2.416 pronósticos).

| Modelo de referencia | Error absoluto en escala logarítmica | Puntuación de Brier del pico | Cobertura del intervalo del 80 % |
|---|---|---|---|
| Persistencia (último valor conocido) | 1,68 | 0,151 | 0,73 |
| Media estacional | 1,63 | 0,127 | 0,77 |
| Media del distrito | 1,49 | 0,116 | 0,72 |
| Modelo lineal con historial del desplazamiento | 1,46 | 0,122 | 0,75 |

- El modelo con historial y la media del distrito empatan en error; la media del distrito es mejor en la probabilidad de pico.
- En los meses en que empieza un pico, el error se duplica (de 1,2 a casi 3 en escala logarítmica).
- Ninguna referencia cumple el criterio de calibración fijado de antemano: todas subestiman los valores altos.

## 4.5 Fechas de publicación medidas

- **Red de ACNUR:** la descarga del 3 de octubre de 2026 llegaba hasta agosto y no incluía septiembre. Al inicio de cada mes, el último dato disponible es el de dos meses antes.
- **Lluvia estimada por satélite (Climate Hazards Group InfraRed Precipitation with Station data, CHIRPS):** los archivos mensuales se publican entre 9 y 26 días después de terminar el mes; al inicio de cada mes, la lluvia disponible es también la de dos meses antes.
- **Eventos de conflicto (ACLED):** solo existe una versión revisada; la mediana de modificación de los eventos es de 1.199 días después del evento. Su aporte se tratará como una cota optimista.

# 5. Cambios respecto al plan y su justificación

: Tabla 4. Cambios, motivo y evidencia.

| Cambio | Motivo | Evidencia |
|---|---|---|
| Variable respuesta: red de ACNUR por distrito de origen, en lugar de la serie de la Organización Internacional para las Migraciones | La serie prevista no existe: son varios instrumentos distintos que no pueden encadenarse | Auditoría de datos y decisión metodológica 1 |
| La medición pasa a ser un objetivo propio | Los instrumentos concuerdan poco (correlación de 0,23) | Resultados de concordancia (sección 4.1) |
| Regla explícita para distinguir ceros de datos faltantes | La red no registra ceros y su cobertura cambia | Decisión metodológica 2 y figura de cobertura |
| Conjunto principal de 52 distritos | Solo esos distritos tienen cobertura estable en 2018–2023 | Decisión metodológica 2 |
| Pronóstico al inicio de cada mes, con datos de hasta dos meses antes, para el mes siguiente | Retraso de publicación medido y ventana de activación del marco nacional de sequía | Decisión metodológica 3 y sección 4.5 |
| Evaluación en tres etapas fijadas de antemano | Evitar estimaciones optimistas y decisiones tomadas después de ver resultados | Decisión metodológica 3 y pre-registro |
| Distribución con colas pesadas en escala logarítmica | La binomial negativa inicial producía resultados dominados por la dispersión; el fenómeno se concentra en picos | Enmiendas 1 y 2 de la decisión 3 |
| Comparador más exigente para cada métrica | La media del distrito superó al modelo con historial en la probabilidad de pico | Enmienda 3 de la decisión 3 |
| Serie de modelos más modesta; sin aprendizaje profundo como modelo principal | Unas 3.700 celdas dependientes, no 8.880 independientes | Decisión metodológica 4 |
| Bloque climático ampliado a vegetación, humedad del suelo y temperatura | Son los indicadores de los umbrales oficiales de sequía | Enmienda 1 de la decisión 4 |
| Bibliografía corregida | Errores de autoría, año e identificador en la versión anterior | Registro de verificación de fuentes |

# 6. Cómo se garantiza la objetividad

El progreso puede comprobarse de forma independiente por seis vías:

1. **Decisiones antes que resultados.** Cada decisión metodológica está registrada con su fecha, sus alternativas y sus consecuencias, y se tomó antes de ver los resultados que podría afectar.
2. **Historial fechado.** Todo el código y la documentación están en un repositorio con cambios fechados. La congelación de los modelos de referencia tiene una etiqueta propia (5 de octubre de 2026), anterior a cualquier evaluación en el periodo de prueba.
3. **Huellas digitales.** Cada archivo de datos y cada resultado clave tiene su huella digital (hash con el algoritmo SHA-256) registrada, de modo que cualquier cambio posterior se detecta.
4. **Enmiendas declaradas.** Los ajustes del diseño se registran como enmiendas fechadas, con el motivo y el diagnóstico que las justifica. Por ejemplo, el cambio de distribución estadística se basó en la incoherencia entre la métrica y la distribución, no en mejorar la posición de una referencia.
5. **Resultados negativos conservados.** Que ninguna referencia cumpla el criterio de calibración se reporta tal cual, sin segundas rondas de ajuste.
6. **Separación estricta de periodos.** El periodo de prueba (2024–2026) solo se ha inspeccionado de forma descriptiva (cobertura y totales). No se ha relacionado con predictores ni se ha calculado sobre él ninguna métrica de modelo.

# 7. Estado por objetivo específico

: Tabla 5. Estado de cada objetivo específico.

| Objetivo | Estado | Evidencia | Pendiente |
|---|---|---|---|
| 1. Medición | Avanzado | Concordancia entre instrumentos, cobertura y revisiones | Redactar el primer artículo; búsqueda en Scopus y Web of Science |
| 2. Datos | En curso | Variable respuesta, límites, lluvia, conflicto e índices climáticos | Vegetación, humedad del suelo, temperatura y vulnerabilidad |
| 3. Modelos | Diseño cerrado | Referencias evaluadas y congeladas; serie de modelos definida | Ajustar los modelos con predictores |
| 4. Evaluación | Diseño cerrado | Tarea, etapas y métricas fijadas | Aplicarla tras congelar el pre-registro |
| 5. Interpretación | No iniciado | Criterios definidos (importancia predictiva, no causal) | Depende de los modelos |
| 6. Acción anticipatoria | Iniciado | Umbrales oficiales de Somalia documentados | Verificar los umbrales frente al desplazamiento observado |

# 8. Requisitos para el depósito

: Tabla 6. Documento de Actividades del Doctorando.

| Requisito | Horas | Situación |
|---|---|---|
| Artículo en revista del Journal Citation Reports | 0 de 300 | Candidato: el primer artículo, sobre la comparación de instrumentos |
| Dos congresos internacionales | 0 de 100 | Por elegir |
| Actividades formativas | 469 de 600 | Faltan 131 horas |
| **Total** | **469 de 1.000** | |

# 9. Pendientes y riesgos

: Tabla 7. Pendientes y riesgos, con su respuesta prevista.

| Pendiente o riesgo | Efecto | Respuesta prevista |
|---|---|---|
| Datos de la Unidad de Análisis de Seguridad Alimentaria y Nutrición (FSNAU) y del sistema de información sobre agua y tierras de Somalia (SWALIM), gestionados por la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO) | Sin ellos, el bloque de vulnerabilidad es más pobre | Consulta interna en curso; si no llegan, se usan la Clasificación Integrada de las Fases de la Seguridad Alimentaria y los precios del Programa Mundial de Alimentos, y se declara la limitación |
| Vegetación, humedad del suelo y temperatura | Bloque climático incompleto | Descarga con Google Earth Engine o directamente desde Copernicus y la NASA |
| Cobertura menor en 2024–2026 | Los resultados de prueba no se generalizan al noroeste | Evaluación solo en celdas observables y resultados por nivel de cobertura |
| Conflicto sin versión en tiempo real | Aporte del conflicto sobreestimado | Comparar siempre modelos con y sin conflicto; reportar el aporte como cota optimista |
| Extracción de conflicto hasta marzo de 2026 | No cubre el final del periodo de prueba | Nueva extracción antes de evaluar |
| Réplica prospectiva en un año de El Niño fuerte (índice de +2,16 en julio–septiembre de 2026) | Periodo poco representativo | Interpretarla como réplica, no como prueba principal |
| Cambio de metodología de la red de ACNUR sin documentar | Posible ruptura en la serie | Consulta enviada a ACNUR; sin respuesta, se analiza la estabilidad por periodos |
| Badhan y Dhahar sin polígono oficial | Clima y conflicto aproximados en dos distritos | Verificar su ubicación |
| Búsqueda bibliográfica solo en OpenAlex | No basta para afirmar novedad | Repetirla en Scopus y Web of Science |

# 10. Próximos pasos

El orden es estricto, porque de él depende la validez del diseño:

1. Completar los predictores de clima y vulnerabilidad, con su fecha real de publicación.
2. Guardar cada mes la descarga de la red de ACNUR, con su fecha.
3. Congelar el pre-registro, con una etiqueta fechada en el repositorio.
4. Ajustar los modelos (lineal, jerárquico y de árboles de decisión potenciados) solo con los datos de desarrollo.
5. Hacer la evaluación confirmatoria de 2024–2026 una sola vez, con el modelo elegido.
6. Hacer la réplica prospectiva durante al menos doce meses desde septiembre de 2026.

En paralelo se redactará el primer artículo y se repetirá la búsqueda bibliográfica en Scopus y Web of Science.

# 11. Decisiones que se solicitan a la dirección

1. **Visto bueno a las cuatro decisiones metodológicas:** variable respuesta, regla para distinguir ceros de datos faltantes con el conjunto de 52 distritos, tarea predictiva con su evaluación, y serie de modelos con sus predictores. Es el requisito para congelar el pre-registro.
2. **Revista para el primer artículo**, con su indexación verificada.
3. **Dos congresos internacionales** para presentar la medición y el diseño de evaluación.

Toda la tesis usa datos abiertos y agregados por distrito, sin información personal.

# Anexo. Productos y evidencias {.unnumbered}

: Tabla A1. Productos del periodo y su ubicación en el repositorio del proyecto.

| Producto | Ubicación |
|---|---|
| Documento de tesis, versión de octubre de 2026 | thesis/word/ y thesis/chapters/ |
| Registro de las cuatro decisiones metodológicas | docs/decisions/ |
| Pre-registro (borrador listo para congelar) | docs/06_PREREGISTRATION.md |
| Auditoría de datos (técnica y resumen) | docs/07 y docs/08 |
| Registro de fuentes verificadas | docs/02_VERIFIED_SOURCES.md y docs/referencias_verificacion/ |
| Plan del primer artículo y resultados de concordancia | docs/articulos/ y outputs/p1/ |
| Resultados de los modelos de referencia | outputs/baselines_v1/ (etiqueta: baselines-frozen-2026-10-05) |
| Scripts de exploración, análisis y predictores | scripts/ |
| Configuración del proyecto con huellas digitales | config/config.yaml |
| Presentación de seguimiento | thesis/presentaciones/ |
