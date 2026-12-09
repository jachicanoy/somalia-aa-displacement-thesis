---
lang: es-ES
toc-title: "Índice"
---

# Propósito de este informe {.unnumbered}

Este informe resume el trabajo hecho en la tesis desde el seguimiento de octubre de 2026. En aquella reunión, la dirección indicó dejar la fase de diseño y concentrarse en el desarrollo, empezando por la limpieza de los datos. El informe explica qué se hizo con esa indicación, qué se encontró, qué cambió y qué decisiones se solicitan.

Cada afirmación remite a una evidencia verificable en el repositorio del proyecto: un documento, un resultado numérico, una prueba automática o un cambio fechado. Acompaña a la presentación de la reunión del 10 de diciembre de 2026.

# 1. Resumen

- **Los datos están limpios, actualizados y documentados.** Todas las fuentes llegan ahora hasta octubre o noviembre de 2026. Cada archivo original tiene fecha de acceso, licencia y huella digital (hash), y cada tabla tiene su diccionario de datos.
- **La limpieza encontró y corrigió errores reales.** El más importante: la extracción de ACLED de abril repetía la mayoría de los eventos de Somalia, y la tabla de conflicto de octubre los contaba casi dos veces. No afectaba a ningún resultado, porque aún no se había usado en modelos.
- **El código está consolidado en un paquete con 32 pruebas automáticas.** El paquete reproduce exactamente los resultados de octubre: la variable respuesta y las referencias no cambian.
- **La matriz de predictores está construida sin fugas de información.** Tiene 76 distritos, 108 meses de origen y 58 predictores. Ninguna variable usa información posterior al momento de predecir, y eso se comprueba de forma automática.
- **El pre-registro está completo y listo para congelar.** Fija hipótesis, modelos, regla de selección, métricas, análisis de sensibilidad e interpretación de cada resultado posible, incluido el nulo.
- **Todavía no se ha relacionado ningún predictor con el desplazamiento.** Eso empieza después de congelar el pre-registro, para lo que se solicita el visto bueno de la dirección.

# 2. Indicación del último seguimiento y cómo se atendió

: Tabla 1. Indicación de la dirección y respuesta.

| Indicación (octubre de 2026) | Respuesta |
|---|---|
| Pasar del diseño al desarrollo | Plan de desarrollo en seis pasos (D1–D6) con criterios de cierre; D1–D4 completados el 8 y 9 de diciembre |
| Priorizar la limpieza de datos | Código consolidado y probado (D1); fuentes actualizadas, verificadas y corregidas (D2) |
| Concentrarse en una línea | La capacidad predictiva a un mes vista frente a referencias congeladas; el resto (P1, V3) avanza en paralelo sin desviar el núcleo |

# 3. Trabajo realizado

: Tabla 2. Trabajo realizado el 8 y 9 de diciembre de 2026.

| Paso | Trabajo | Producto |
|---|---|---|
| Estado del arte | Clasificación de la carpeta de bibliografía (43 archivos) y búsqueda de literatura de 2025–2026 | Síntesis y tabla de posicionamiento; 17 referencias nuevas verificadas y 11 pendientes |
| D1 | Consolidación del código en un paquete de Python con pruebas automáticas | Paquete `somdisp`, manifiesto de datos originales y diccionarios de datos |
| D2 | Actualización y verificación de predictores: clima, índices oceánicos, conflicto, vulnerabilidad, población y medios de vida | Tablas por distrito y mes con su fecha de disponibilidad |
| D3 | Matriz de diseño con la información disponible en cada mes de origen | Matriz de 8.208 filas y 58 predictores, con controles de fuga de información |
| D4 | Pre-registro completo de la evaluación predictiva | Documento listo para congelar |

# 4. Resultados

## 4.1 Estado del arte: trabajos cercanos y hueco de la tesis

La revisión identificó siete trabajos muy cercanos. Ninguno combina los elementos que definen esta tesis.

: Tabla 3. Trabajos más próximos y lo que no hacen.

| Trabajo | Qué hace | Hueco que deja |
|---|---|---|
| Project Jetson (ACNUR) | Pronóstico de llegadas mensuales en 18 regiones, a 1–3 meses | Escala regional; sin evaluación publicada con latencia real |
| Thalheimer et al. (2023) | Efectos de clima y conflicto sobre el desplazamiento (PRMN 2016–2018) | Asociación, no predicción fuera de muestra |
| Zens y Thalheimer (2025) | Modelo bayesiano de corto plazo | Solo conflicto |
| Tárraga et al. (2024) | Descubrimiento causal con PRMN semanal por distrito, 2016–2023 | Sin evaluación fuera de muestra ni incertidumbre de medición |
| ACNUR y LIST (2025–) | Pronóstico de desplazamiento por inundación con el PSMN | Solo inundación; no se localizó un artículo revisado |
| CLIFDEW-GRID, ACNUR (2026) | Ensamble de aprendizaje automático en rejilla para África | Desplazamiento transfronterizo; falla en los picos |
| OIM-DTM y DRC (2026) | Proyecciones trimestrales por distrito | Sin verificación publicada |

**Aporte defendible:** una evaluación pre-registrada fuera de periodo con la latencia real de publicación; la medición tratada como fuente explícita de incertidumbre; sequía, inundación y conflicto en un mismo marco frente a referencias congeladas; métricas de inicio de pico y calibración; y la verificación de los umbrales oficiales de acción anticipatoria. Antes de afirmar novedad en un artículo, la búsqueda se repetirá en Scopus y Web of Science.

El trabajo de ACNUR con el Luxembourg Institute of Science and Technology es un competidor directo: usa el mismo dato y aún no está publicado. Conviene avanzar con rapidez.

## 4.2 Predictores disponibles

: Tabla 4. Familias de predictores (ADR-0004).

| Familia | Variables | Fuente | Datos hasta |
|---|---|---|---|
| Historia del desplazamiento | Mismas variables que la referencia B3 | PSMN (ACNUR) | oct-2026 |
| F1 · Clima observado | SPI-1/3/6, vegetación (NDVI), humedad del suelo, temperatura máxima; media de distritos vecinos | CHIRPS, ERA5-Land, MODIS | oct/nov-2026 |
| F2 · Índices oceánicos | ONI (El Niño) y DMI (dipolo del Índico) | NOAA CPC, ERSSTv5 | nov-2026 |
| F3 · Conflicto | Eventos y víctimas a 1, 3 y 6 meses, por tipo y en vecinos | ACLED | nov-2026 |
| F4 · Vulnerabilidad | Clasificación compatible con IPC; precios y términos de intercambio | FEWS NET, FSNAU | oct-2026 |
| F4 · Estáticas | Población 2017 y zonas de medios de vida | WorldPop, FEWS NET | — |

El manifiesto de datos originales registra 110 archivos con su huella digital. Cualquier cambio posterior en un dato original se detecta.

## 4.3 Problemas detectados durante la limpieza y su corrección

: Tabla 5. Problemas encontrados y respuesta.

| Problema | Efecto | Corrección |
|---|---|---|
| La extracción de ACLED de abril repetía filas (75.445 filas para 39.583 eventos de Somalia) | La tabla de conflicto de octubre contaba eventos y víctimas casi dos veces (74.699 eventos frente a 39.172 únicos) | Eliminación de duplicados por identificador de evento, con prueba automática; reconstrucción con la extracción del 9 de diciembre |
| Los precios del WFP en HDX terminan en noviembre de 2021, aunque la ficha indica una actualización reciente | No cubren el periodo de prueba | Precios de mercado de FSNAU desde la API pública de FEWS NET (39 mercados, 2002–2026) |
| El IPC oficial en HDX empieza en 2021 | No cubre la mitad del periodo de desarrollo | Clasificación compatible con IPC de FEWS NET como serie única 2016–2026; IPC oficial como análisis de sensibilidad |
| La serie DMI de NOAA PSL se detuvo en mayo de 2026 | No cubre la réplica prospectiva | DMI recalculado entero con ERSSTv5, sin empalmar fuentes (r = 0,82 con la serie anterior) |
| El servidor de CHIRPS cambió de ruta | La descarga automática fallaba | Código actualizado; reproducción exacta de meses antiguos comprobada |
| El atributo de tipo de zona de medios de vida de FEWS NET está mal codificado | Clasificaciones erróneas (zonas pastorales como agropastorales) | Sistema de vida fijado por el nombre oficial de cada zona |

**Otros resultados útiles para el artículo de medición (P1):**

- Entre las exportaciones del PSMN del 3 de octubre y del 9 de diciembre solo cambian tres meses recientes, y en menos del 1 %. La latencia de dos meses se confirma.
- Entre las extracciones de ACLED de abril y diciembre (eventos de 2015 a marzo de 2026), se eliminaron 18 eventos, se añadieron 8, cambiaron las víctimas de 3 y el distrito de 79. A escala distrito-mes, esos cambios de distrito importan: el aporte del conflicto se seguirá tratando como cota optimista.

**Limitaciones que se declaran:**

- Solo la mitad de los distritos tiene un mercado propio. Entre el 53 % y el 71 % de los valores de precios por distrito y mes son medianas regionales, por lo que la señal de precios es sobre todo regional.
- Faltan los Outlooks de FEWS NET de febrero y junio de 2025, por la interrupción del servicio. Dentro del periodo de prueba, la información de inseguridad alimentaria llega a tener hasta 12 meses de antigüedad; se mide con una variable propia.

## 4.4 Matriz de diseño sin fuga de información

La matriz tiene una fila por distrito y mes de origen: 76 distritos y 108 orígenes, de enero de 2018 a diciembre de 2026, con 58 predictores y sin la variable objetivo. Cada familia entra solo con lo que estaba publicado al inicio del mes.

: Tabla 6. Información disponible al inicio del mes t.

| Familia | Corte | Evidencia |
|---|---|---|
| Historia del desplazamiento | t−2 | Exportaciones del PSMN del 3 de octubre y del 9 de diciembre |
| CHIRPS, ERA5-Land y NDVI | t−2 | Publicación medida: entre 9 y 26 días después de fin de mes |
| ACLED | t−1 | ADR-0003; versión única revisada, interpretada como cota optimista |
| ONI y DMI | t−2 | ONI de septiembre–noviembre y ERSSTv5 de noviembre, publicados el 3 de diciembre |
| Precios FSNAU | mes del precio + 2 | Regla conservadora |
| Outlook de FEWS NET | mes del informe + 2 | El Outlook de junio de 2019 se emitió el 1 de julio de 2019 |

**Controles superados:**

1. **Corte por familia:** ninguna fila de las nueve familias usa un mes posterior al permitido.
2. **Invariancia por truncamiento:** al borrar todos los datos posteriores a un origen de desarrollo (junio de 2021) y a uno de prueba (marzo de 2025), la fila de ese origen sale idéntica.
3. **Concordancia con las referencias:** las variables de historia del desplazamiento coinciden exactamente con las de las referencias congeladas en octubre. Así, cualquier mejora frente a ellas vendrá de la información nueva y no de una definición distinta.

## 4.5 Pre-registro

El pre-registro (`docs/06_PREREGISTRATION.md`, versión 0.9) está completo y se propone congelarlo justo después de la reunión. Fija:

- **Hipótesis.** H1: el modelo elegido supera a la referencia B3 en error absoluto en escala logarítmica, a un mes vista, en el periodo de prueba 2024–2026. H2, solo si H1 se cumple: supera a la referencia B2 en la puntuación de Brier del evento pico.
- **Modelos.** M1 lineal, M2 jerárquico (pendientes de clima y conflicto por sistema de vida) y M3 de árboles potenciados (LightGBM), todos con la misma capa de distribución predictiva que las referencias.
- **Selección.** Una sola especificación, elegida en el periodo de desarrollo. Si un modelo más simple no se distingue estadísticamente del mejor, se elige el simple. Esa especificación se evalúa una sola vez en el periodo de prueba.
- **Incertidumbre.** Bootstrap de bloques sobre distritos y meses, con 1.000 réplicas.
- **Sensibilidades.** Ocho análisis descriptivos, entre ellos la ablación por familias, la latencia de tres meses, otros umbrales de observación y el IPC oficial en lugar de FEWS NET.
- **Interpretación de cada resultado posible**, escrita antes de verlo. Un resultado nulo se reporta tal cual, sin reajustar el modelo.

**Decisiones de construcción que se someten a validación:**

1. El SPI se calcula por el método de McKee (distribución gamma con masa en cero, climatología 1981–2017), que es el estándar de los disparadores oficiales de sequía en Somalia.
2. La media de los distritos vecinos se usa solo en seis variables (SPI-3, vegetación, humedad del suelo, temperatura máxima, eventos y víctimas), para no duplicar la dimensión sin una hipótesis que lo justifique.
3. Los precios se estandarizan con la propia historia de cada distrito hasta el mes del precio, porque la serie empieza en 2016 y no admite una climatología fija.
4. Los días secos consecutivos no se construyen, porque requieren lluvia diaria. Se declara como limitación.

# 5. Cambios respecto al plan y su justificación

: Tabla 7. Cambios desde octubre.

| Cambio | Motivo | Evidencia |
|---|---|---|
| Precios de FSNAU en lugar de precios del WFP | Los del WFP en HDX terminan en 2021 | ADR-0004, nota de implementación 2 |
| Clasificación de FEWS NET en lugar del IPC oficial | El IPC oficial en HDX empieza en 2021; se mantiene un solo instrumento | ADR-0004, nota de implementación 2 |
| Tabla de conflicto reconstruida | Duplicados en la extracción de abril | ADR-0004, nota de implementación 4 |
| DMI calculado con ERSSTv5 | La fuente anterior se detuvo en mayo de 2026 | ADR-0004, nota de implementación 6 |
| Climatologías fijas anteriores a 2018 | Evitar que datos del periodo de estudio entren en la normalización | ADR-0004 y documento 16 |

Ninguno de estos cambios modifica los ADR-0001 a 0004. Son notas de implementación que concretan las fuentes ya previstas.

# 6. Cómo se garantiza la objetividad

1. **Decisiones antes que resultados.** Todas las decisiones de datos y de construcción se tomaron sin relacionar ningún predictor con la variable respuesta.
2. **Historial fechado.** Cada paso está en un commit del repositorio, con su descripción.
3. **Huellas digitales.** Cada archivo original tiene su hash en el manifiesto.
4. **Pruebas automáticas.** Las 32 pruebas comprueban la regla de ceros y faltantes, la ausencia de fuga de información y la reproducción exacta de los resultados de octubre.
5. **Errores documentados.** Los problemas de datos encontrados se registran con su efecto y su corrección, no se corrigen en silencio.

# 7. Estado por objetivo específico

: Tabla 8. Estado de cada objetivo específico.

| Objetivo | Octubre de 2026 | Diciembre de 2026 | Pendiente |
|---|---|---|---|
| 1. Medición | Avanzado | Avanzado; nuevas evidencias de revisión (PSMN, ACLED) | Redactar P1; búsqueda en Scopus y Web of Science |
| 2. Datos | En curso | **Completado**: todas las familias con fecha de disponibilidad | Mantener las descargas mensuales |
| 3. Modelos | Diseño cerrado | Especificaciones y rejillas fijadas en el pre-registro | Ajustar en el periodo de desarrollo (D5) |
| 4. Evaluación | Diseño cerrado | Prueba jerárquica, métricas y sensibilidades pre-registradas | Evaluación confirmatoria (D6) |
| 5. Interpretación | No iniciado | Criterios fijados (importancia predictiva, no causal) | Depende de los modelos |
| 6. Acción anticipatoria | Iniciado | Sin cambios | Verificar los umbrales oficiales frente al desplazamiento observado |

# 8. Requisitos para el depósito

: Tabla 9. Documento de Actividades del Doctorando (situación de octubre de 2026).

| Requisito | Horas | Situación |
|---|---|---|
| Artículo en revista del Journal Citation Reports | 0 de 300 | Candidato: P1, medición PRMN frente a DTM |
| Dos congresos internacionales | 0 de 100 | Por elegir |
| Actividades formativas | 469 de 600 | Faltan 131 horas |
| **Total** | **469 de 1.000** | |

# 9. Pendientes y riesgos

: Tabla 10. Pendientes y riesgos, con su respuesta prevista.

| Pendiente o riesgo | Efecto | Respuesta prevista |
|---|---|---|
| Trabajo de ACNUR y LIST con el mismo dato | Pérdida de novedad si publica antes | Priorizar P1 y una versión temprana del artículo predictivo |
| Señal de precios mayoritariamente regional | Menor resolución espacial de F4 | Declarar como limitación; FSNAU EW-EA si llega por vía interna |
| Conflicto sin versión en tiempo real | Aporte del conflicto sobreestimado | Comparar siempre con y sin conflicto; reportar como cota optimista |
| Hueco de FEWS NET en 2025 | Información antigua en parte de V2 | Variable de antigüedad del informe; resultados por año |
| Réplica prospectiva en un año de El Niño fuerte y dipolo positivo | Periodo poco representativo | Interpretarla como réplica, no como prueba principal |
| Visto bueno pendiente de los ADR | Cambios tras congelar se convierten en enmiendas | Solicitarlo en esta reunión |

# 10. Próximos pasos

1. Incorporar las observaciones de la dirección y congelar el pre-registro con una etiqueta fechada en el repositorio.
2. D5: ajustar M1, M2 y M3 en el periodo de desarrollo y elegir la especificación confirmatoria.
3. D6: evaluación confirmatoria en 2024–2026, una sola vez.
4. Réplica prospectiva (V3): exportar el PSMN el primer día de cada mes.
5. En paralelo: redacción del artículo P1.

# 11. Decisiones que se solicitan a la dirección

1. **Visto bueno a los ADR-0001 a 0004:** variable respuesta; regla de ceros y conjunto de 52 distritos; tarea predictiva, validación y métricas; modelos y predictores.
2. **Visto bueno al pre-registro**, en particular a la regla de selección, a la prueba jerárquica y a las cuatro decisiones de construcción del apartado 4.5.
3. **Revista para el artículo P1**, con su indexación verificada.
4. **Dos congresos internacionales** para presentar la medición y el diseño de evaluación.

# Anexo. Documentos para revisión, datos y código {.unnumbered}

Los documentos de gobierno del proyecto se entregan en Word en la carpeta `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12`. Cada archivo indica en su primera página la ruta de su fuente en Markdown y el commit del repositorio del que procede. Los datos no se versionan en git; se indica su ruta en el equipo del doctorando.

: Tabla A1. Documentos para revisión (Word), por orden de prioridad.

| Documento | Archivo |
|---|---|
| Pre-registro (D4) | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\06_PREREGISTRATION.docx` |
| ADR-0001 · Variable respuesta | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\ADR-0001-variable-respuesta.docx` |
| ADR-0002 · Regla de ceros y distritos | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\ADR-0002-cobertura-ceros-distritos.docx` |
| ADR-0003 · Horizonte, validación y métricas | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\ADR-0003-horizonte-validacion.docx` |
| ADR-0004 · Modelos y predictores (notas 2–6) | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\ADR-0004-modelos-predictores.docx` |
| Guion de la reunión del 10 de diciembre | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\17_REUNION_DIRECCION_2026-12-10.docx` |
| Estado del arte y bibliografía clasificada | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\13_ESTADO_ARTE_2026-12.docx` |
| Matriz de diseño (D3) | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\16_D3_MATRIZ_DISENO.docx` |
| Consolidación del código (D1) | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\14_D1_CONSOLIDACION_PIPELINE.docx` |
| Registro de fuentes verificadas | `C:\ULoyola_PhD_Thesis\thesis\word\revision_direccion_2026-12\02_VERIFIED_SOURCES.docx` |

: Tabla A2. Datos, código y otros productos.

| Producto | Ruta |
|---|---|
| Matriz de diseño (76 distritos × 108 orígenes, 58 predictores) | `C:\ULoyola_PhD_Thesis\data\processed\design_matrix_asof.csv` |
| Predictores por distrito y mes (tablas intermedias) | `C:\ULoyola_PhD_Thesis\data\interim\predictors\` |
| Datos originales descargados (solo lectura) | `C:\ULoyola_PhD_Thesis\data\raw\` |
| Huellas digitales de los 110 archivos originales | `C:\ULoyola_PhD_Thesis\data\MANIFEST.sha256` |
| Diccionarios de datos | `C:\ULoyola_PhD_Thesis\data\dictionaries\` |
| Parámetros del proyecto (semilla, rezagos, climatologías) | `C:\ULoyola_PhD_Thesis\config\config.yaml` |
| Código del paquete | `C:\ULoyola_PhD_Thesis\src\somdisp\` |
| Scripts de construcción D1–D3 | `C:\ULoyola_PhD_Thesis\scripts\pipeline\` |
| Pruebas automáticas (32) | `C:\ULoyola_PhD_Thesis\tests\` |
| Guía de descargas manuales | `C:\ULoyola_PhD_Thesis\docs\15_DESCARGAS_MANUALES.md` |
| Estado del proyecto | `C:\ULoyola_PhD_Thesis\docs\01_STATUS.md` |
| Presentación de la reunión | `C:\ULoyola_PhD_Thesis\thesis\presentaciones\Seguimiento_tesis_Achicanoy_2026-12-10.pptx` |
| Este informe | `C:\ULoyola_PhD_Thesis\thesis\word\Avances_fase_desarrollo_2026-12.docx` |
