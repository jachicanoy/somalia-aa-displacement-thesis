**MODELAMIENTO DE PATRONES DE MOVILIDAD HUMANA**

**EN SITUACIONES DE EMERGENCIA**

*El caso de Somalia*

**Jerson A. Achicanoy**

*Tesis doctoral en Ciencia de Datos*

*Documento base — versión 2026-10. Revisión tras la auditoría de datos del 2026-10-03 (`docs/07_AUDITORIA_DATOS_RAW_TECNICO.md`). Sustituye a la versión de marzo de 2026, que se conserva en `thesis/source/` y en el historial de git.*

> **Convenciones de esta versión.** Todas las referencias están pendientes de verificación en `docs/02_VERIFIED_SOURCES.md` (regla 2 de `CLAUDE.md`). `[VERIFICAR]` marca además cifras y atribuciones concretas que requieren fuente primaria; `[SOSPECHOSA]` marca referencias con indicios de error. `✎ NOTA DEL AUTOR` marca decisiones pendientes, que se registrarán como ADR en `docs/decisions/`.

# 1. Introducción

En las últimas décadas, el estudio de cómo y por qué las personas se desplazan —en particular durante crisis y emergencias climáticas— ha suscitado un interés creciente tanto en la academia como entre quienes toman decisiones de política pública. Cuando sequías e inundaciones afectan a poblaciones con alta vulnerabilidad, comprender en qué condiciones las personas abandonan sus hogares tiene consecuencias operacionales directas: estos desastres desarticulan medios de vida, deterioran economías locales y ponen a prueba la resiliencia de comunidades enteras (Black et al., 2011). Por ello, estudiar la movilidad humana en contextos de crisis es relevante tanto para la investigación como para la preparación y la respuesta ante emergencias: en la medida en que sea posible anticipar dónde y cuándo aumentará el desplazamiento, la asistencia puede planificarse con mayor antelación (World Bank, 2021).

Sin embargo, persisten vacíos relevantes en la literatura. Buena parte de la investigación disponible describe eventos individuales o examina un único factor a la vez (Pulitzer Center, 2020) [VERIFICAR: fuente periodística; sustituir por literatura revisada por pares]. Los enfoques que consideran simultáneamente variables ambientales, económicas, sociales y de conflicto son menos frecuentes, y su capacidad predictiva fuera de muestra rara vez se evalúa frente a referencias simples.

Esta tesis evalúa hasta qué punto, y bajo qué condiciones, la información disponible sobre clima, conflicto, vulnerabilidad y características territoriales permite anticipar patrones de desplazamiento interno en Somalia. El objetivo no es obtener el modelo de mayor rendimiento, sino producir evidencia reproducible sobre la capacidad predictiva incremental de distintas familias de información, evaluada fuera de muestra con un esquema de validación compatible con la estructura temporal y espacial de los datos y con criterios pre-registrados. La utilidad operacional para la acción anticipatoria se analiza como una cuestión distinta, que requiere considerar umbrales, horizontes, incertidumbre y costes de error.

El documento se organiza de la siguiente manera: el Capítulo 2 presenta el marco teórico; el Capítulo 3 describe Somalia como caso de estudio, incluidas las fuentes de datos sobre desplazamiento; el Capítulo 4 plantea el problema, los objetivos, las preguntas y las hipótesis; el Capítulo 5 detalla la metodología propuesta; el Capítulo 6 recoge las interpretaciones pre-declaradas de los posibles resultados; y el Capítulo 7 resume las contribuciones esperadas y las líneas de investigación futura.

## 1.1 La magnitud del desplazamiento inducido por el clima

La movilidad asociada al clima es ya un desafío de escala global. Cada año, millones de personas son desplazadas por desastres (IDMC, 2024) [VERIFICAR]. El Banco Mundial proyecta, en sus escenarios Groundswell, que para 2050 hasta 216 millones de personas podrían desplazarse dentro de sus propios países, con mayor concentración en África subsahariana, Asia meridional y América Latina (World Bank, 2021) [VERIFICAR cifra y alcance de los escenarios]. Estas proyecciones dependen de supuestos de escenario y no son pronósticos de corto plazo, pero ilustran la magnitud del fenómeno.

Comprender plenamente esta magnitud no se limita a contabilizar a las personas desplazadas; exige un conocimiento profundo de sus condiciones y necesidades, suficientemente preciso como para diseñar intervenciones que atiendan la crisis inmediata y sienten las bases para una resiliencia de largo plazo.

## 1.2 Vacíos en los modelos tradicionales de migración

Los modelos tradicionales de migración tienden a privilegiar determinantes económicos o sociales —como las oportunidades de empleo o la estabilidad política— y a tratar los factores ambientales como secundarios (Black et al., 2011). Cuando la planificación se apoya en representaciones incompletas del proceso, las respuestas pueden llegar tarde o dirigirse a lugares equivocados. Que omitir los factores ambientales empeore la predicción en un contexto concreto es, sin embargo, una hipótesis empírica que debe evaluarse, no un supuesto.

## 1.3 La movilidad humana en emergencias como sistema complejo

Uno de los principales desafíos analíticos es que las decisiones de movilidad en situaciones de emergencia raramente obedecen a una causa única. Por el contrario, el desplazamiento emerge de la interacción de múltiples factores:

- **Características de la amenaza:** intensidad, duración, velocidad de aparición (súbita vs. de evolución lenta), alcance espacial e impactos en cascada (por ejemplo, inundaciones → falla de infraestructura → riesgos para la salud).

- **Exposición:** asentamientos en llanuras aluviales o zonas costeras, calidad de la vivienda, densidad urbana y ubicación de infraestructuras.

- **Vulnerabilidad y capacidad adaptativa:** pobreza, desigualdad, calidad de la gobernanza, acceso a ahorros o crédito, restricciones a la movilidad y redes sociales.

- **Limitaciones y poblaciones 'atrapadas':** algunos hogares enfrentan riesgos extremos pero no pueden desplazarse debido a barreras económicas, legales, de salud o sociales —un tema central en los estudios sobre movilidad climática—.

Las perspectivas clásicas sobre migración —como el modelo de factores de atracción y expulsión (push-pull)— ofrecen una intuición útil, pero resultan demasiado lineales cuando se aplican a contextos de emergencia. El informe Foresight subrayó que el cambio ambiental opera frecuentemente a través de canales económicos, políticos y demográficos, y que los resultados migratorios dependen de combinaciones contextualmente específicas de factores, más que de una única causa climática (Foresight, 2011). Esto motiva el desarrollo de modelos capaces de representar relaciones no lineales, efectos de interacción, dependencia espacial y dinámicas temporales con efectos rezagados.

## 1.4 El rol de las tecnologías avanzadas en la predicción de la migración

El aprendizaje automático ofrece herramientas para representar relaciones no lineales, interacciones y efectos rezagados entre múltiples factores, difíciles de especificar a priori en modelos paramétricos simples. Su ventaja en la predicción del desplazamiento no está garantizada: depende del tamaño y la calidad de los datos, de la estabilidad del proceso generador y del esquema de validación. En contextos de datos escasos y no estacionarios, modelos simples o referencias ingenuas pueden competir con métodos más complejos (véase la sección 2.4). Por ello, esta tesis evalúa la complejidad adicional por su capacidad predictiva incremental frente a referencias razonables.

## 1.5 La necesidad de herramientas predictivas para la toma de decisiones

Quienes toman decisiones humanitarias necesitan información anticipada para priorizar recursos. La OIM señala que los enfoques basados en datos pueden ayudar a identificar zonas de alto riesgo, proyectar desplazamientos y orientar la planificación de la asistencia (IOM, 2020) [VERIFICAR atribución]. Conviene, sin embargo, distinguir la cadena completa: **capacidad predictiva → umbral de decisión → alerta → acción**. Un modelo con capacidad predictiva no constituye por sí mismo un sistema de alerta temprana; su utilidad operacional depende del horizonte de anticipación, de la incertidumbre, de los costes de falsos positivos y negativos y de la capacidad institucional para actuar a tiempo.

# 2. Marco teórico y antecedentes

## 2.1 Movilidad humana: definición y alcance conceptual

La movilidad humana es un fenómeno multidimensional que abarca un espectro amplio de movimientos de población: desde el desplazamiento forzado interno y la migración internacional, hasta la movilidad estacional, circular y transfronteriza. En el marco conceptual de la Organización Internacional para las Migraciones (OIM), la movilidad humana comprende cualquier movimiento de personas independientemente de su duración, composición y causas, incluyendo la migración de refugiados, personas desplazadas, migrantes económicos y personas que se movilizan por reagrupamiento familiar o razones de adaptación (IOM, 2019) [VERIFICAR definición literal en el glosario de la OIM].

Para los propósitos de esta investigación, el foco se sitúa en la movilidad de emergencia: aquella que ocurre como respuesta directa o indirecta a shocks climáticos agudos o eventos de crisis sostenidos que deterioran las condiciones de habitabilidad, los medios de vida y la seguridad física de una población. Es pertinente distinguir entre el desplazamiento forzado —donde la decisión de moverse está dictada por la imposibilidad de quedarse— y la migración adaptativa —donde la movilidad constituye una estrategia deliberada de resiliencia frente a presiones ambientales progresivas (Black et al., 2011; Foresight, 2011).

Esta distinción tiene implicaciones metodológicas profundas. Mientras que la migración adaptativa puede modelarse con variables de largo plazo —tendencias climáticas, degradación de suelos, inseguridad alimentaria estructural—, el desplazamiento forzado agudo exige modelos capaces de capturar señales de corto plazo, umbrales críticos y dinámicas no lineales (Rigaud et al., 2018). Ambos tipos de movilidad coexisten en Somalia, lo que subraya la necesidad de marcos de modelamiento integrados.

## 2.2 Teorías y modelos explicativos de la migración

Las teorías clásicas de la migración ofrecen un punto de partida útil, aunque insuficiente para capturar la complejidad de los contextos de emergencia. El modelo de factores de atracción y expulsión (push-pull), propuesto originalmente por Lee (1966), postula que la decisión migratoria resulta de la ponderación de condiciones desfavorables en el origen frente a condiciones atractivas en el destino. Sin embargo, esta aproximación asume racionalidad plena, información perfecta y ausencia de barreras, supuestos que rara vez se cumplen en contextos de crisis (Massey et al., 1993).

La teoría de la nueva economía de la migración laboral (NELM) amplía este marco al incorporar la dimensión colectiva y familiar de la decisión migratoria, reconociendo que los hogares diversifican estratégicamente sus fuentes de ingreso mediante la migración de algunos de sus miembros. Esta perspectiva es especialmente relevante en economías pastorales y agrícolas como la somalí, donde la movilidad estacional del ganado y de las personas constituye un mecanismo histórico de gestión del riesgo climático (Findley, 1994; Massey et al., 1993).

El informe Foresight (2011) representó un hito conceptual al desafiar la linealidad del vínculo clima-migración, argumentando que el cambio climático opera como un multiplicador de vulnerabilidades existentes: no produce migración directamente, sino que interactúa con factores económicos, políticos, demográficos e institucionales para hacer más o menos probable que las personas se muevan. Este enfoque abrió la puerta a modelos multivariados que reconocen la existencia de poblaciones atrapadas (trapped populations) —aquellas que, pese a estar en riesgo extremo, no pueden desplazarse debido a barreras financieras, físicas, legales o sociales—.

Más recientemente, el enfoque de sistemas complejos ha ganado terreno en los estudios de movilidad humana. Desde esta perspectiva, el desplazamiento emerge de múltiples factores en interacción no lineal: la severidad del shock climático, la vulnerabilidad estructural del hogar, la calidad de la gobernanza local, la accesibilidad de las rutas de evacuación y la presencia de redes sociales en potenciales destinos (Niva et al., 2021; Garip, 2025). Esta complejidad requiere herramientas analíticas capaces de modelar interacciones, umbrales y dependencias espaciotemporales, lo que ha impulsado el interés por el aprendizaje automático aplicado a la predicción de flujos migratorios.

## 2.3 Shocks climáticos y movilidad: tipología y mecanismos

La relación entre cambio climático y movilidad humana opera a través de dos grandes tipologías de eventos que se diferencian en escala temporal, mecanismos causales y tipo de respuesta poblacional.

**Los shocks de aparición súbita (rapid-onset hazards)** —inundaciones, ciclones tropicales, deslizamientos de tierra— generan desplazamientos abruptos, masivos y de corta duración. En Somalia, las inundaciones ribereñas de los ríos Shabelle y Juba son el ejemplo más recurrente: las temporadas de lluvias se asocian con desplazamientos espacialmente localizados y concentrados en el tiempo (Momeni & Bircan, 2024). El episodio de noviembre de 2023 afectó a más de 2,4 millones de personas y desplazó a cerca de un millón en 36 distritos (Abdirahman et al., 2024) [VERIFICAR cifras con fuente primaria, p. ej. OCHA].

**Los estresores de evolución lenta (slow-onset stressors)** —sequías prolongadas, degradación de suelos, escasez crónica de agua— operan con horizontes temporales más largos y producen presiones acumulativas que erosionan gradualmente los medios de vida y la resiliencia de los hogares. Entre 1990 y 2020, Somalia registró más de 12 episodios de sequía severa que generaron dos hambrunas (1991-92 y 2011) y múltiples crisis de desplazamiento masivo (Momeni & Bircan, 2024) [VERIFICAR con fuente primaria]. La sequía del Cuerno de África entre 2020 y 2023 —resultado de cinco estaciones consecutivas por debajo de la media— situó a más de 6,1 millones de personas en condición de crisis alimentaria o peor (FEWSNET/FSNAU/IPC, 2022) [VERIFICAR; en §3.2 figuran 6 millones: unificar cifra y fecha].

Un elemento crítico en la literatura reciente es el reconocimiento del nexo clima-conflicto como tercer eje explicativo de la movilidad en contextos frágiles. En Somalia, la escasez de recursos naturales exacerba las disputas por tierra y agua entre comunidades pastorales y agrícolas, y, según International Crisis Group (2025) [VERIFICAR], Al-Shabaab ha utilizado el acceso al agua como instrumento de control territorial. En términos predictivos, esto implica evaluar la señal climática junto con la de seguridad y su interacción, y tener en cuenta que el conflicto también condiciona qué desplazamientos llegan a observarse.

## 2.4 Ciencia de datos y aprendizaje automático aplicados a la predicción de movilidad

El uso de métodos computacionales para modelar y predecir la movilidad humana ha experimentado una expansión acelerada en la última década. Sin embargo, la predicción en situaciones de desastre presenta desafíos fundamentalmente distintos a la movilidad en condiciones de normalidad. Una revisión sistemática reciente sobre aprendizaje automático para movilidad en desastres (Malekzadeh & Long, 2025) [SOSPECHOSA: DOI con marcador de posición] identificó que el campo está subexplorado y limitado por la escasez de datos de entrenamiento representativos y la dificultad de transferir modelos entre contextos. Esta limitación es especialmente aguda en estados frágiles con capacidades estadísticas limitadas como Somalia.

Los modelos de gravedad y radiación se han utilizado ampliamente para estimar flujos migratorios, pero no incorporan de forma directa la heterogeneidad de los determinantes del desplazamiento de emergencia ni las dinámicas asociadas a shocks climáticos (Simini et al., 2025) [SOSPECHOSA: el título citado sostiene que los modelos tipo gravedad describen bien la movilidad; revisar si la cita respalda esta afirmación]. Los modelos de ensamble —random forests y gradient boosting— permiten incorporar múltiples predictores y relaciones no lineales. Niva et al. (2021) reportan [VERIFICAR método y alcance] que un modelo de aprendizaje automático con variables de capacidad adaptativa, estrés ambiental y factores políticos explicaba los patrones globales de migración neta mejor que especificaciones convencionales; se trata de capacidad explicativa a escala global, no de predicción del desplazamiento de emergencia.

La integración de datos de teledetección —imágenes satelitales, NDVI, mapas de cobertura del suelo y estimaciones de humedad— ha abierto nuevas posibilidades para la generación de indicadores a escala subdistrital, particularmente valiosos donde las estadísticas administrativas son deficientes. Momeni y Bircan (2024) aplicaron la arquitectura U-Net entrenada con imágenes Sentinel [VERIFICAR: Sentinel-2 aquí, Sentinel-1 y -2 en §3.4] para producir mapas de cambio de cobertura asociados a eventos de sequía e inundación en Somalia, y reportan una asociación con los registros de desplazamiento [VERIFICAR qué fuente de desplazamiento utilizan].

En el ámbito de la analítica humanitaria, Pham y Luengo-Oroz (2023) [SOSPECHOSA: sin URL ni DOI] habrían encontrado que, en regiones de baja densidad de Somalia, los modelos ingenuos superaban a los de aprendizaje automático, mientras que en regiones de alta densidad como Banadir el aprendizaje automático ofrecía ventajas. De confirmarse, este resultado subraya la importancia de comparar siempre con referencias ingenuas y de considerar la heterogeneidad espacial en el diseño y la evaluación de los modelos.

# 3. Antecedentes: Somalia como caso de estudio

## 3.1 Perfil de vulnerabilidad climática y humanitaria

Somalia representa uno de los contextos de mayor vulnerabilidad climática a escala global. Según el índice ND-GAIN [VERIFICAR], el país se sitúa de manera consistente entre los estados con mayor exposición y menor capacidad adaptativa del mundo, combinando una alta dependencia de la agricultura y el pastoralismo de secano con instituciones frágiles, gobernanza debilitada por décadas de conflicto y una infraestructura básica severamente deteriorada. El Banco Mundial clasifica a Somalia entre los países más empobrecidos del mundo —con una proporción muy elevada de la población bajo la línea internacional de pobreza [VERIFICAR cifra y línea de pobreza con fuente primaria del Banco Mundial]—, y figura entre los países con mayor número de personas desplazadas [VERIFICAR con ACNUR o IDMC; la cita disponible (Momeni & Bircan, 2024) es secundaria].

El régimen climático somalí se caracteriza por dos estaciones de lluvias —Gu (marzo-mayo) y Deyr (octubre-diciembre)— y una variabilidad interanual muy elevada, fuertemente modulada por los ciclos ENSO. Las temperaturas medias han aumentado aproximadamente 1,5°C desde 1990 y las proyecciones para 2050 apuntan a un incremento adicional de entre 1,5°C y 2,8°C, acompañado de mayor irregularidad e intensidad de los eventos de precipitación (ICRC, 2021; RCCC-Climate Centre, 2024) [VERIFICAR cifras de calentamiento observado y proyectado]. Este patrón genera una paradoja hidrometeorológica característica del Cuerno de África: períodos de sequía severa interrumpidos por eventos de precipitación extrema que producen inundaciones repentinas, con consecuencias devastadoras sobre comunidades ya debilitadas por la escasez anterior.

A diciembre de 2023, Somalia registraba aproximadamente 4 millones de personas en situación de desplazamiento interno —una cifra que ha fluctuado al alza a lo largo de la última década—, con el país figurando como el quinto del mundo en número de nuevos desplazamientos internos por desastres en 2023, con 2 millones de nuevos eventos (IDMC, 2024) [VERIFICAR con GRID 2024].

## 3.2 Shocks climáticos recientes y patrones de desplazamiento

El período 2020-2023 configuró el episodio de sequía más severo registrado en Somalia en cuatro décadas [VERIFICAR]. Cinco estaciones consecutivas de lluvias por debajo de la media produjeron pérdidas masivas de ganado y cosechas, colapso de los medios de vida pastorales y agropastorales, y un incremento sostenido en los flujos de personas desplazadas hacia centros urbanos y periurbanos. En el punto álgido de la crisis (primer trimestre de 2023), más de 6 millones de personas —el 38% de la población— se encontraban en condición de Crisis (IPC Fase 3) o superior (FEWSNET/FSNAU/IPC, 2022; ReliefWeb, 2023) [VERIFICAR con el análisis IPC correspondiente; unificar con §2.3].

La ciudad de Baidoa ejemplifica la dinámica urbana del desplazamiento climático somalí. Durante la sequía de 2022, recibió más de 500.000 personas desplazadas en sus asentamientos periféricos, desbordando la capacidad de los servicios municipales y generando tensiones sobre tierra, agua y saneamiento entre comunidades desplazadas y de acogida (Abdi et al., 2025) [VERIFICAR con fuente primaria, p. ej. DTM o CCCM]. Las inundaciones de noviembre de 2023, por su parte, afectaron a 2,4 millones de personas en 36 distritos y desplazaron a cerca de un millón, constituyendo uno de los peores desastres hídricos registrados en la historia del país (Abdirahman et al., 2024) [VERIFICAR].

La OIM, a través de la Matriz de Seguimiento del Desplazamiento (DTM), produce en Somalia varios conjuntos de datos sobre desplazamiento. La auditoría realizada para esta tesis (`docs/07_AUDITORIA_DATOS_RAW_TECNICO.md`) muestra que no forman una serie única, sino productos de **instrumentos distintos que miden conceptos distintos**:

- **Mobility Tracking (2016–2017):** stock de población desplazada por distrito, con cobertura creciente entre rondas (de 9 a 61 distritos en 2017) y causas registradas como indicadores binarios.
- **Flow Monitoring (2017–2018):** personas en tránsito por puntos de monitoreo; no mide desplazamiento por distrito.
- **Baseline 2 (rondas de 2020–2022, 2023–2024 y 2024):** instantáneas del stock por asentamiento, levantadas de forma escalonada y con una proporción significativa de asentamientos declarados inaccesibles.
- **Emergency Trends Tracking (ETT):** llegadas semanales de desplazados con la causa principal de la mayoría; primero solo por sequía en Gedo y Bay (2022–2023) y, desde octubre de 2023, multi-amenaza en un conjunto de distritos que cambia según la crisis, el acceso y la financiación (entre 2 y 39 distritos por semana; solo cinco con registro casi continuo).

Tres rasgos de estos datos condicionan el diseño de la tesis. Primero, no pueden concatenarse sin demostrar antes la equivalencia de los instrumentos. Segundo, la cobertura del ETT es intencional —centros urbanos de recepción priorizados— y solo se registran las semanas con llegadas, por lo que no se distingue entre ausencia de llegadas y ausencia de evaluación. Tercero, el origen y la causa se registran para la mayoría de los recién llegados, según informantes clave, de modo que no existen flujos origen-destino completos. El proceso de observación es, por tanto, parte del problema que debe modelarse. Existe además una fuente con una serie más larga: la red de monitoreo de protección y retorno liderada por ACNUR (PRMN), actualmente denominada Protection and Solutions Monitoring Network (PSMN), cuyos datos registran flujos de desplazamiento por semana, distrito de salida y de llegada y motivo entre enero de 2016 y agosto de 2026. Su cobertura se mantiene relativamente estable entre 2018 y 2023, disminuye a partir de 2024 y la serie se revisa retrospectivamente. Es también un proceso de observación intencional —una red de monitores cuya huella depende del acceso— y no es equivalente al ETT, por lo que ambas fuentes no pueden concatenarse (auditoría, Paso 09). La elección entre ellas, o su uso como estudios separados, se registrará en el ADR-0001.

## 3.3 El nexo clima-conflicto y sus implicaciones para el modelamiento

Uno de los rasgos distintivos del contexto somalí es la imposibilidad de disociar el desplazamiento climático del desplazamiento por conflicto. Somalia lleva más de tres décadas en un estado de inseguridad severa, con Al-Shabaab controlando amplias zonas rurales del centro y sur del país. La interacción entre shocks climáticos y conflicto armado opera en ambas direcciones: la escasez de recursos naturales exacerba la competencia entre grupos y alimenta el reclutamiento en milicias; a su vez, el conflicto limita la capacidad de las comunidades para migrar, diversificar medios de vida o acceder a asistencia humanitaria (UNHCR, 2024; International Crisis Group, 2025).

Abdi et al. (2025) [VERIFICAR contenido] describen que, en zonas controladas por Al-Shabaab, la decisión de desplazarse durante la sequía de 2022 no dependía únicamente de la intensidad del shock climático, sino también del riesgo de represalias por abandonar el territorio del grupo. Para el modelamiento, esto tiene dos implicaciones: las variables de conflicto y control territorial deben considerarse explícitamente como posibles predictores, y el acceso restringido condiciona qué desplazamientos se observan. Si las zonas de menor acceso están sub-representadas en los datos, el error de predicción en ellas no puede evaluarse con la misma fiabilidad que en el resto.

La evidencia disponible señala también el fenómeno de la urbanización forzada como resultado de largo plazo de los ciclos de desplazamiento. Según el Norwegian Refugee Council (NRC), la tasa de urbanización en Somalia es una de las más altas de África [VERIFICAR] —impulsada no por el crecimiento económico sino por el desplazamiento acumulado—, y una proporción significativa de los desplazados lleva más de una década en esa condición, sin retorno viable a sus comunidades de origen (NRC/DRC, 2021; IOM, 2023).

## 3.4 Estado del arte en el modelamiento de movilidad para Somalia

La producción académica específicamente orientada al modelamiento cuantitativo de la movilidad en Somalia ha crecido significativamente en los últimos años, aunque sigue siendo reducida en relación con la magnitud y complejidad del fenómeno. Los estudios existentes se agrupan en tres líneas metodológicas principales.

La primera línea corresponde a los modelos econométricos de series de tiempo. Mohamed et al. (2025), en un estudio publicado en Frontiers in Climate, aplicaron un modelo ARDL para explorar las relaciones de largo y corto plazo entre precipitación, temperatura y migración neta en Somalia para el período 1990-2022. Reportan una asociación entre mayor precipitación y menores presiones migratorias que no alcanza significancia estadística, lo que los autores atribuyen a la alta variabilidad del fenómeno y a la intermitencia de los registros en contextos de fragilidad estatal. La variable es la migración neta nacional anual, un concepto distinto del desplazamiento interno subnacional que estudia esta tesis.

La segunda línea emplea técnicas de teledetección y análisis geoespacial. El estudio de Momeni y Bircan (2024), publicado en PLOS ONE, utilizó imágenes Sentinel-1 y Sentinel-2 para entrenar modelos de segmentación semántica (U-Net) que generan mapas de cambio de cobertura asociados a eventos de inundación y sequía en 29 distritos entre 2016 y 2019. Los autores reportan que la sequía produce desplazamientos geográficamente difusos y temporalmente rezagados, mientras que las inundaciones generan desplazamientos localizados y prácticamente sincrónicos con el evento.

La tercera línea aplica modelos de red y aprendizaje automático. Dirie et al. (2024), publicados en Global Environmental Change, modelaron los patrones de red del desplazamiento interno y reportan que los flujos siguen una lógica de cascada convergente hacia nodos clave —Mogadiscio/Banadir, Baidoa y Kismayo—. Kyriazi (2018) [SOSPECHOSA: sin URL ni DOI] aplicó aprendizaje automático al desplazamiento en Somalia y reporta que los factores de conflicto eran los determinantes más fuertes hacia Banadir, mientras que el clima adquiría mayor peso en regiones con menor intensidad de conflicto.

En la literatura revisada hasta ahora —una revisión no sistemática, que deberá completarse con una búsqueda sistemática documentada antes de afirmar la ausencia de estudios— se identifican tres brechas relevantes: (i) son escasas las evaluaciones fuera de muestra de modelos predictivos multi-amenaza (sequía, inundación, conflicto) con un horizonte prospectivo definido y comparados con referencias ingenuas; (ii) los trabajos existentes suelen agregar a escala regional o nacional y rara vez tratan explícitamente el proceso de observación de los datos de desplazamiento (cobertura intencional, cambios de instrumento, datos faltantes no aleatorios); y (iii) no se ha encontrado un análisis de la equidad del error de predicción que distinga entre el error del modelo y el sesgo de observación. Estas brechas justifican la presente tesis, con la cautela de que su delimitación final depende de la revisión sistemática.

# 4. Planteamiento del problema

A pesar de la urgencia del fenómeno, muchos enfoques operacionales y académicos sobre movilidad en emergencias continúan enfrentando limitaciones sustanciales:

- Fragmentación de los factores determinantes: los elementos ambientales, sociales y económicos suelen modelarse de forma independiente, lo que reduce tanto el poder explicativo como el predictivo.

- Problemas de generalización entre eventos: los modelos calibrados para un tipo específico de amenaza o para una región determinada no se transfieren de manera confiable a otros contextos.

- Orientación predominantemente descriptiva: gran parte de los estudios sigue siendo retrospectiva, lo cual tiene valor científico pero resulta insuficiente para la gobernanza anticipatoria.

- Limitaciones y sesgos en los datos: la información sobre desplazamiento puede ser incompleta, estar desfasada, ser inconsistente entre países o estar sesgada hacia las crisis más visibles; además, su cobertura puede depender de la propia crisis, del acceso y de la financiación.

**Problema central:** *los gobiernos y los actores humanitarios requieren modelos que puedan anticipar la movilidad en contextos de crisis con suficiente precisión, interpretabilidad y robustez para respaldar decisiones concretas. Sin embargo, los flujos de modelamiento existentes frecuentemente no integran factores heterogéneos, no cuantifican la incertidumbre de manera apropiada ni logran generalizarse entre contextos, y rara vez se comparan con referencias simples bajo un esquema de validación que respete la estructura temporal y espacial de los datos.*

## 4.1 Objetivo general y objetivos específicos

**Objetivo general:** evaluar hasta qué punto, y bajo qué condiciones, la información sobre amenazas climáticas, conflicto, vulnerabilidad y características territoriales permite anticipar patrones de desplazamiento interno en Somalia, mediante modelos predictivos evaluados fuera de muestra frente a referencias apropiadas, y analizar en qué condiciones esos pronósticos podrían apoyar la acción anticipatoria.

**Objetivos específicos:**

1.  O1 — Integración de datos: construir un conjunto de datos reproducible que vincule, en una unidad espacial y temporal definida mediante ADR, señales de amenaza, indicadores de exposición y vulnerabilidad, conflicto y la variable de desplazamiento seleccionada, documentando el proceso de observación de cada fuente (cobertura, cambios de instrumento, datos faltantes) y la disponibilidad temporal de cada variable.

2.  O2 — Ingeniería de características: construir variables espaciotemporales (anomalías, umbrales, rezagos e interacciones como amenaza × vulnerabilidad o amenaza × conflicto) usando únicamente información disponible en el momento de la predicción; los umbrales y las normalizaciones se estiman solo con datos de entrenamiento.

3.  O3 — Desarrollo y comparación de modelos: evaluar una escalera de complejidad proporcional al tamaño muestral —referencias ingenuas (persistencia, media estacional), modelos lineales y de conteo, ensambles regularizados y, si los datos lo justifican, modelos espaciotemporales bayesianos— y medir la capacidad predictiva incremental de cada familia de predictores.

4.  O4 — Evaluación orientada a la decisión: evaluar el desempeño con métricas definidas antes del análisis confirmatorio y alineadas con el uso previsto (detección de picos o zonas críticas, calibración, pérdida asimétrica, cuantificación de la incertidumbre), siempre en comparación con las referencias.

5.  O5 — Interpretabilidad y equidad: describir qué información contribuye a la predicción, sin interpretarlo como causalidad, y evaluar si el error se distribuye de forma desigual entre territorios o grupos, distinguiendo el error del modelo del sesgo derivado del proceso de observación.

6.  O6 — Traducción a la acción anticipatoria: analizar bajo qué condiciones de horizonte, incertidumbre y costes de error los pronósticos podrían informar umbrales de decisión, siguiendo la cadena predicción → umbral → alerta → acción.

## 4.2 Preguntas de investigación e hipótesis de trabajo

**PI1.** ¿Qué familias de información (amenaza climática, conflicto, vulnerabilidad, acceso) aportan capacidad predictiva incremental sobre el desplazamiento en Somalia, respecto a referencias basadas solo en la historia de la propia serie?

***H1:** La información de amenaza por sí sola no supera a las referencias basadas en la persistencia; la incorporación de indicadores de vulnerabilidad, acceso y conflicto mejora el desempeño fuera de muestra según la métrica principal pre-registrada.*

**PI2.** ¿En qué medida difieren las respuestas de movilidad ante amenazas de aparición súbita (inundaciones) frente a estresores de evolución lenta (sequía)?

***H2:** Las inundaciones generan picos de desplazamiento más pronunciados a corto plazo; las sequías se capturan mejor mediante características rezagadas y proxies de medios de vida.*

> **✎ NOTA DEL AUTOR:** *En el ETT, la causa registrada es la de la mayoría de los recién llegados, según informantes clave. La comparación entre amenazas debe interpretarse con esta limitación.*

**PI3.** ¿En qué medida logran los modelos generalizar entre regiones, eventos y períodos de tiempo distintos dentro de Somalia?

***H3:** Las validaciones que respetan la estructura temporal y espacial (origen móvil, exclusión de distritos o de eventos) producen estimaciones de desempeño inferiores a las de particiones aleatorias; estas últimas se usan solo como diagnóstico del sesgo optimista, nunca para evaluar los modelos.*

**PI4.** ¿Pueden los pronósticos probabilísticos y con intervalos calibrados mejorar la utilidad para la toma de decisiones operacionales en comparación con los pronósticos puntuales?

***H4:** La incertidumbre calibrada mejora las decisiones de asignación de recursos, incluso cuando la precisión puntual es similar entre modelos, evaluado con un marco explícito de costes y pérdidas.*

> **✎ NOTA DEL AUTOR:** *Las preguntas y las hipótesis se fijarán de forma definitiva en el pre-registro (`docs/06_PREREGISTRATION.md`) una vez decidida la variable respuesta (ADR-0001). Pregunta adicional candidata: ¿en qué medida el proceso de observación (cobertura intencional, acceso, cambios de instrumento) condiciona la capacidad predictiva estimada?*

# 5. Metodología

> **✎ NOTA DEL AUTOR:** *Este capítulo está en construcción. A continuación se estructura lo que debería ir en cada sección, con indicaciones de lo que necesito desarrollar, las decisiones que debo tomar y los elementos que debo documentar con mayor precisión.*

## 5.1 Diseño general de la investigación

Esta investigación adopta un diseño cuantitativo, longitudinal y de naturaleza predictiva. El enfoque metodológico combina técnicas de ciencia de datos —ingeniería de características, aprendizaje automático supervisado y evaluación de modelos— con principios del análisis geoespacial y la econometría de datos de panel, aplicados al contexto específico de Somalia como caso de estudio.

> **✎ NOTA DEL AUTOR:** *Precisar el tipo de diseño: estudio de caso único (Somalia) con análisis longitudinal o con algún componente comparativo (p. ej., Etiopía o Kenia). La justificación de Somalia como caso único no puede basarse en una serie DTM mensual por distrito desde 2015, que no existe como serie homogénea (§3.2); debe basarse en los datos realmente disponibles tras el ADR-0001.*

## 5.2 Fuentes de datos y proceso de integración

El estudio utilizará fuentes de datos secundarias provenientes de organismos internacionales, plataformas de monitoreo humanitario y servicios de observación de la Tierra. Las fuentes principales incluyen:

- **DTM-OIM Somalia:** varios instrumentos no equivalentes (§3.2). Candidato a variable respuesta: el ETT nacional: llegadas semanales por asentamiento con la causa principal, desde octubre de 2023, con cobertura intencional y cambiante.

- **UNHCR PRMN/PSMN:** flujos de desplazamiento por semana, distrito de salida y de llegada y motivo, enero de 2016 a agosto de 2026 (exportación del tablero PSMN; versión anterior en HDX hasta agosto de 2023, CC BY). Candidato principal a variable respuesta: huella de monitoreo estable en 2018–2023 y reducida desde 2024, sin registro de ceros y con revisiones retrospectivas que obligan a versionar cada descarga. La elección entre ETT y PRMN, o su uso como estudios separados, se registrará en el ADR-0001.

- **CHIRPS (y, como alternativas a evaluar, ERA5 o PERSIANN):** precipitación en cuadrícula para calcular anomalías, índices de sequía (SPI, SPEI) y extremos. Los CSV derivados existentes (por región, con umbrales calculados sobre 1995–2025) no se utilizarán: los índices se recalcularán desde la fuente, a nivel de distrito y con climatologías estimadas solo con datos de entrenamiento.

- **MODIS / Sentinel-2 / Landsat:** imágenes satelitales para derivar el índice NDVI (proxy de vegetación y productividad agropastoral), mapas de inundación y cobertura del suelo (no disponibles aún en el repositorio).

- **ACLED (Armed Conflict Location & Event Data):** eventos de conflicto georreferenciados con tipo de evento, actores y víctimas mortales. El extracto actual cubre Somalia de enero de 2015 a abril de 2026 (74 distritos admin2, identificados solo por nombre). Es una sola versión, con registros modificados mucho después del evento, por lo que se necesita una estrategia de rezagos o de versiones sucesivas para no usar información que no estaba disponible en el momento de la predicción.

- **FEWSNET / IPC / FSNAU:** clasificaciones de seguridad alimentaria trimestrales por distrito (IPC Fases 1-5), que funcionan como proxy integrador de la vulnerabilidad socioeconómica y del impacto acumulado de los shocks (no disponibles aún; la clasificación actual y las proyecciones deben distinguirse y usarse según su fecha de publicación).

- **WorldPop / GHSL:** estimaciones de población a resolución subdistrital y datos de asentamientos humanos (no disponibles aún).

- **OSM / REACH:** datos de accesibilidad vial y distancia a mercados o centros de servicio, relevantes para modelar las restricciones a la movilidad (no disponibles aún).

- **Límites administrativos y tabla de correspondencias de distritos:** necesarios para unir fuentes que usan p-codes OCHA, códigos DTM o solo nombres (por ejemplo, los 17 subdistritos de Banadir comparten un mismo p-code OCHA) (no disponibles aún).

> **✎ NOTA DEL AUTOR:** *Decisiones pendientes (ADR): (a) variable respuesta y fuente (ADR-0001); (b) unidad espacial, incluido el tratamiento de Banadir, y resolución temporal (semana, quincena o mes) (ADR-0002); (c) cómo distinguir la ausencia de llegadas de la ausencia de evaluación con la información de cobertura del ETT; (d) agregación de los ráster climáticos a distrito; (e) tratamiento de los datos faltantes, que no son aleatorios: dependen del acceso, de la financiación y de la propia crisis.*

## 5.3 Ingeniería de características

A partir de las fuentes descritas, se construirán variables explicativas agrupadas en cuatro dimensiones:

- **Señales de amenaza:** SPI-1, SPI-3, SPI-6 (sequía acumulada a 1, 3 y 6 meses), anomalía de NDVI respecto a la media histórica estacional, área inundada derivada de imágenes SAR, temperatura máxima mensual.

- **Exposición y vulnerabilidad:** densidad poblacional, proporción de población en asentamientos informales, clasificación IPC, índice de dependencia de la agricultura/pastoralismo, accesibilidad vial (tiempo de viaje al centro urbano más cercano).

- **Señal de conflicto:** número de eventos de conflicto en el distrito en el mes t y en los 3 meses anteriores, fatalidades por 100.000 habitantes, indicadores de actividad de Al-Shabaab derivados de los actores registrados en ACLED [VERIFICAR viabilidad; ACLED no registra control territorial].

- **Características espaciotemporales:** rezagos de la variable dependiente (número de desplazados t-1, t-2, t-3), efectos de vecindad espacial (media ponderada del desplazamiento en distritos adyacentes), interacciones (SPI × IPC; área inundada × densidad poblacional).

> **✎ NOTA DEL AUTOR:** *Decisiones críticas: (1) umbral de 'evento de inundación' (cuantil del área inundada o percentil histórico), calculado solo con datos de entrenamiento; (2) los rezagos de la variable respuesta pueden incluirse como predictores siempre que estuvieran disponibles en el momento de la predicción —el riesgo de leakage no está en el rezago en sí, sino en la latencia de publicación de los datos y en ventanas mal definidas—, y la persistencia debe ser además una referencia explícita; (3) índices compuestos de vulnerabilidad frente a variables originales: con muestras pequeñas son preferibles los índices o una regularización fuerte a dejar que el modelo aprenda muchos pesos; (4) cada variable debe documentar su fecha de disponibilidad (IPC y ACLED se publican con retraso y se revisan).*

## 5.4 Modelos propuestos

Se entrenará y comparará un conjunto de modelos que cubren distintos niveles de complejidad y distintos supuestos sobre la estructura de los datos:

- **Referencias:** persistencia (último valor observado), media estacional o climatología por distrito y, cuando proceda, modelos lineales o de conteo simples. El modelo de gravedad solo es aplicable si se dispone de flujos origen-destino, que el ETT no proporciona de forma completa.

- **Modelos de conteo y lineales regularizados:** Poisson o binomial negativa con efectos por distrito; modelos de valla o con inflación de ceros solo si los ceros se observan realmente.

- **Modelos de ensamble de árboles:** Random Forest y XGBoost/LightGBM, que permiten capturar relaciones no lineales e interacciones sin especificación a priori, con regularización y profundidad limitada dada la escala muestral.

- **Modelos espaciotemporales probabilísticos:** modelos de efectos mixtos con estructura de correlación espacial (INLA/BYM), que producen intervalos de credibilidad y permiten incorporar dependencia espacial explícita.

- **Aprendizaje profundo:** no se prevé como modelo principal; solo se consideraría si el tamaño y la estructura de los datos lo justificaran de forma explícita.

> **✎ NOTA DEL AUTOR:** *La estimación anterior (~74 distritos × ~120 meses ≈ 8.880 observaciones) no es alcanzable con los datos disponibles: con el ETT nacional, el panel observado cubre el 21,7 % de las combinaciones distrito-semana entre octubre de 2023 y septiembre de 2026, y solo cinco distritos tienen registro casi continuo. El tamaño efectivo será del orden de cientos a pocos miles de observaciones con fuerte dependencia temporal y espacial, lo que favorece modelos simples y regularizados. Queda por decidir si el problema es de regresión (número de llegadas) o de clasificación (superación de un umbral), lo que determina las métricas.*

## 5.5 Estrategia de validación

La estrategia de validación se fijará en el pre-registro antes de ajustar cualquier modelo y deberá respetar la dependencia temporal y espacial de los datos. Se contemplan los siguientes esquemas:

- **Validación temporal con origen móvil (rolling-origin):** entrenamiento con la información disponible hasta cada origen de predicción y evaluación en el horizonte siguiente. Los periodos concretos dependen de la variable respuesta elegida (con el ETT nacional, la serie comienza en octubre de 2023).

- **Validación espacial (exclusión de distritos o regiones):** para evaluar la generalización a unidades no vistas, limitada por el reducido número de distritos con cobertura continua.

- **Validación por evento:** exclusión de episodios concretos (p. ej., las inundaciones del Deyr de 2023, al inicio de la serie ETT) para evaluar la robustez ante shocks infrecuentes. La sequía de 2022 solo está cubierta por los ETT regionales de Bay y Gedo, que no son equivalentes al ETT nacional.

- **Prueba prospectiva:** se valorará usar como conjunto de prueba principal semanas publicadas después de la congelación del pre-registro, ya que todos los datos actuales se han inspeccionado a nivel de cobertura.

- **Particiones aleatorias:** solo como diagnóstico del sesgo optimista (H3), nunca para evaluar modelos.

> **✎ NOTA DEL AUTOR:** *Debo definir las métricas antes del análisis confirmatorio y registrarlas en el pre-registro. Para la toma de decisiones humanitarias, el recall de zonas críticas (¿qué porcentaje de los distritos con desplazamiento mayor que X se identifica correctamente?) es más relevante que el RMSE global. Debo construir una función de pérdida asimétrica que penalice más el falso negativo (no predecir un desplazamiento real) que el falso positivo. También debo documentar la calibración de las predicciones probabilísticas con diagramas de fiabilidad (reliability diagrams).*

## 5.6 Interpretabilidad y análisis de equidad

Para garantizar que los modelos sean comprensibles y éticamente responsables, se aplicarán técnicas de interpretabilidad post-hoc:

- **SHAP (SHapley Additive exPlanations):** para cuantificar la contribución de cada variable a las predicciones individuales y globales, e identificar los predictores de mayor peso por tipo de shock y región. Las contribuciones se interpretan como importancia predictiva bajo el modelo, no como efectos causales.

- **Análisis de dependencia parcial (PDP/ICE):** para visualizar las relaciones no lineales entre las variables clave y la variable dependiente.

- **Análisis de equidad del error:** descomposición del error por cuartil de pobreza, tipo de zona (urbana, rural, periurbana) y nivel de acceso humanitario (p. ej., a partir de los motivos de inaccesibilidad de la Baseline 2, que incluyen la presencia de Al-Shabaab), para detectar si el error es sistemáticamente mayor en poblaciones ya desfavorecidas. Como esas zonas también están peor observadas, el análisis debe separar el error del modelo del sesgo de observación.

> **✎ NOTA DEL AUTOR:** *Revisar la literatura sobre equidad algorítmica en contextos humanitarios [VERIFICAR: posibles trabajos de UN Global Pulse y del Alan Turing Institute]. Definir qué se entiende por 'equidad' en este contexto: ¿error predictivo igual entre regiones?, ¿igual recall en zonas de alta vulnerabilidad? Puede ser un aporte diferencial de la tesis, condicionado a lo que muestre la revisión sistemática.*

# 6. Interpretaciones pre-declaradas y discusión

> **✎ NOTA DEL AUTOR:** *Este capítulo se redactará con los resultados. Por ahora recoge cómo se interpretarán los posibles resultados, fijado antes del análisis para evitar interpretaciones a posteriori; la versión definitiva estará en el pre-registro.*

## 6.1 Interpretación de los posibles resultados

Para cada hipótesis se pre-declaran tres escenarios:

- **Resultado positivo:** los modelos con información de amenaza, conflicto y vulnerabilidad superan a las referencias (persistencia, media estacional) en la métrica principal, con una incertidumbre que excluye la ausencia de mejora. Se interpretaría como capacidad predictiva incremental en las condiciones evaluadas (periodo, distritos, horizonte), no como evidencia causal ni de validez general.
- **Resultado mixto:** mejoras solo en algunos distritos, horizontes, tipos de amenaza o periodos. Se describirán las condiciones de la mejora sin generalizarla.
- **Resultado negativo:** ningún modelo supera a las referencias. Es un resultado válido; se analizará si se debe a la información disponible, al proceso de observación o al horizonte, sin reajustar especificaciones a posteriori.

Patrones como el predominio del conflicto en el sur y el centro, el de las señales de sequía rezagadas en el centro-norte o el peso de las inundaciones en los distritos ribereños del Juba y el Shabelle se tratarán como hipótesis exploratorias derivadas de la literatura, no como resultados esperados.

> **✎ NOTA DEL AUTOR:** *Aquí debo planificar la presentación de resultados con mapas coropléticos del error de predicción por distrito, gráficos SHAP por tipo de shock y región, y tablas comparativas del desempeño entre modelos. También debo decidir si presento los resultados para la variable continua (número de desplazados) o si los transformo en una clasificación por umbrales (bajo/medio/alto/crítico) más alineada con los sistemas de alerta temprana operacionales.*

## 6.2 Implicaciones para la investigación

Si los resultados lo sostienen, esta investigación podría contribuir metodológicamente a la analítica predictiva del desplazamiento en contextos de fragilidad estatal en tres aspectos: (i) cuantificar la capacidad predictiva incremental de la información de conflicto frente a modelos solo climáticos; (ii) mostrar cómo cambia la evaluación cuando se usan validaciones y métricas orientadas a la decisión en lugar de métricas estadísticas convencionales; y (iii) analizar si el error de predicción se distribuye de forma desigual y qué parte de esa desigualdad se debe al proceso de observación. Cada contribución está condicionada a los resultados; un resultado negativo en cualquiera de ellas también aporta conocimiento.

> **✎ NOTA DEL AUTOR:** *Aquí debo conectar los resultados con la literatura revisada en los Capítulos 2 y 3, argumentando específicamente en qué difieren los hallazgos de esta tesis respecto a los de Momeni & Bircan (2024), Dirie et al. (2024) y Mohamed et al. (2025). Debo ser preciso sobre qué es genuinamente nuevo y qué es una extensión incremental del conocimiento existente.*

## 6.3 Implicaciones para la práctica humanitaria y la política pública

Si los pronósticos muestran capacidad predictiva suficiente, podrían informar dos procesos operacionales. En la acción anticipatoria, pronósticos con un horizonte compatible con el tiempo necesario para actuar podrían servir de insumo para definir umbrales de activación en los marcos existentes en Somalia [VERIFICAR qué marcos de acción anticipatoria están vigentes y qué agencias los gestionan]. En la planificación humanitaria, los mapas de riesgo de desplazamiento podrían orientar la priorización geográfica del plan de respuesta humanitaria [VERIFICAR la denominación vigente del plan]. En ambos casos, el paso de la predicción a la acción exige definir umbrales, horizontes, tratamiento de la incertidumbre y costes de falsos positivos y negativos; no se deduce automáticamente del desempeño del modelo.

> **✎ NOTA DEL AUTOR:** *Aquí debo hacer contacto con contrapartes en OIM Somalia, OCHA y el DTM para validar que los formatos de salida del modelo (mapas de riesgo, tablas de probabilidad por distrito) son operativamente útiles. Idealmente, organizar un taller de validación con usuarios finales antes de la defensa de la tesis, lo que fortalecerá la credibilidad y el impacto práctico del trabajo.*

# 7. Contribuciones y perspectivas para la investigación futura

## 7.1 Contribuciones principales

Si los resultados lo sostienen, esta investigación aportaría en tres dimensiones complementarias. En lo metodológico, un marco de evaluación predictiva multi-amenaza para contextos de fragilidad estatal que considera explícitamente el conflicto como fuente de información, trata el proceso de observación de los datos de desplazamiento como parte del problema e incorpora la equidad del error en la evaluación. En lo empírico, un conjunto de datos reproducible que articule señales climáticas, de conflicto, de seguridad alimentaria y de movilidad a escala subnacional, documentado con sus limitaciones de cobertura. En lo operacional, un análisis de las condiciones en que los pronósticos podrían informar mecanismos de acción anticipatoria.

## 7.2 Perspectivas para la investigación futura

De cara al futuro, la investigación debería avanzar en cuatro direcciones. Primero, la incorporación de datos en tiempo real —datos de telefonía móvil CDR, flujos de dinero móvil, redes sociales— para reducir la latencia entre el shock y el pronóstico. Segundo, la extensión del marco a otros contextos de fragilidad —Etiopía, Sudán del Sur o Yemen— para evaluar la transferibilidad de los modelos. Tercero, la integración de variables relacionadas con la salud pública —epidemias de cólera, malnutrición aguda— cuya relación con el desplazamiento puede ser bidireccional. Cuarto, el desarrollo de interfaces de visualización interactivas que faciliten el uso de los pronósticos por parte de coordinadores humanitarios con perfiles no técnicos.

> **✎ NOTA DEL AUTOR:** *Aquí también debo explorar la posibilidad de publicar el conjunto de datos construido como un recurso de acceso abierto, lo que tendría valor académico independiente y podría facilitar la colaboración con otros investigadores. Debo consultar con OIM Somalia sobre las restricciones de confidencialidad aplicables a los datos DTM, y revisar los términos de uso de cada fuente (p. ej., ACLED restringe la redistribución), antes de asumir que esto es posible.*

# Referencias

> Ninguna referencia está verificada todavía (estado en `docs/02_VERIFIED_SOURCES.md`). `[SOSPECHOSA]`: indicios de error en los datos bibliográficos. `[NO CITADA]`: no se cita en el texto de esta versión.

Abdi, A., y otros (2025). Human security under climate stress: Environmental peacebuilding pathways in Somalia. Frontiers in Political Science, 7, 1708512. https://doi.org/10.3389/fpos.2025.1708512

Abdirahman, A. K., y otros (2024). Climate-induced humanitarian crisis: Assessing the impact of recent floods and disease outbreaks in Somalia. PMC/NIH. https://pmc.ncbi.nlm.nih.gov/articles/PMC11230792/

Black, R., Bennett, S. R., Thomas, S. M., & Beddington, J. R. (2011). Migration as adaptation. Nature, 478(7370), 447–449.

Dirie, K. A., y otros (2024). Emergent network patterns of internal displacement in Somalia driven by natural disasters and conflicts. Global Environmental Change, 84, 102790. https://doi.org/10.1016/j.gloenvcha.2023.102790

DTM-OIM (2025). Data Update: Climate — Somalia, March 2025 Edition. Displacement Tracking Matrix, IOM Somalia. https://dtm.iom.int/dtm-insights/march-2025-edition/data-update-climate-somalia [NO CITADA]

FEWSNET/FSNAU/IPC (2022). IPC Somalia Food Security and Nutrition Analysis, April 2022. Integrated Food Security Phase Classification.

Findley, S. E. (1994). Does drought increase migration? A study of migration from rural Mali during the 1983–1985 drought. International Migration Review, 28(3), 539–553.

Foresight (2011). Migration and Global Environmental Change: Future Challenges and Opportunities. The Government Office for Science, Londres.

Garip, F. (2025). Climate change and human mobility: Considering context, mechanisms, and selectivity. Population and Development Review. https://doi.org/10.1111/padr.12716

Huang, Z., Xu, S., Wang, M., y otros (2024). Human mobility prediction with causal and spatial-constrained multi-task network. EPJ Data Science, 13, 22. https://doi.org/10.1140/epjds/s13688-024-00460-7 [NO CITADA]

ICRC (2021). When Rain Turns to Dust: Understanding and Responding to the Combined Impact of Armed Conflicts and the Climate and Environment Crisis on People's Lives. Comité Internacional de la Cruz Roja, Ginebra.

IDMC (2024). Global Report on Internal Displacement 2024. Internal Displacement Monitoring Centre, Ginebra.

International Crisis Group (2025). Fighting climate change in Somalia's conflict zones. Crisis Group Report, 14 January 2025. https://www.crisisgroup.org/rpt/316-fighting-climate-change-somalias-conflict-zones

IOM (2019). Glossary on Migration (3rd ed.). International Organization for Migration, Ginebra.

IOM (2020). World Migration Report 2020. IOM, Ginebra.

IOM (2023). Somalia Crisis Response Plan 2023. IOM Somalia.

IOM-FFO (2019). Workshop Report on Forecasting Human Mobility in Contexts of Crises. IOM/Federal Foreign Office, Berlín. [NO CITADA]

Kyriazi, A. (2018). Machine learning for predicting displacement in Somalia. DTM Innovation Lab, IOM. [SOSPECHOSA: sin URL]

Lee, E. S. (1966). A theory of migration. Demography, 3(1), 47–57.

Malekzadeh, N., & Long, J. (2025). Machine learning for human mobility during disasters: A systematic literature review. International Journal of Disaster Risk Reduction (in press). https://doi.org/10.1016/j.ijdrr.2025.0000X [SOSPECHOSA: DOI marcador de posición]

Massey, D. S., Arango, J., Hugo, G., Kouaouci, A., Pellegrino, A., & Taylor, J. E. (1993). Theories of international migration: A review and appraisal. Population and Development Review, 19(3), 431–466.

Mohamed, A. A., Omar, I. M., Yusuf, A. M., & Omar, M. M. (2025). Climate change and migration dynamics in Somalia: A time series analysis of environmental displacement. Frontiers in Climate, 6, 1529420. https://doi.org/10.3389/fclim.2024.1529420

Momeni, R., & Bircan, T. (2024). Deciphering climate-induced displacement in Somalia: A remote sensing perspective. PLOS ONE, 19(8), e0304202. https://doi.org/10.1371/journal.pone.0304202

Niva, V., y otros (2021). World's human migration patterns in 2000–2019 unveiled by high-resolution data. Nature Human Behaviour, 5, 1500–1512.

NRC/DRC (2021). No Going Back: The New Urban Face of Internal Displacement in Somalia. Norwegian Refugee Council / Danish Refugee Council.

Pham, P., & Luengo-Oroz, M. (2023). Predicting displacement in Somalia. IOM/DTM Innovation Series. [SOSPECHOSA: sin URL]

Pulitzer Center (2020). The Great Climate Migration. https://pulitzercenter.org/projects/great-climate-migration [fuente periodística: sustituir]

RCCC-Climate Centre (2024). Country Profile: Somalia. Red Cross Red Crescent Climate Centre. https://www.climatecentre.org/wp-content/uploads/RCCC-Country-profiles-Somalia_2024_final.pdf

ReliefWeb (2023). Somalia Drought 2015–2024. OCHA/ReliefWeb. https://reliefweb.int/disaster/dr-2015-000134-som

Rigaud, K. K., de Sherbinin, A., Jones, B., y otros (2018). Groundswell: Preparing for Internal Climate Migration. Banco Mundial, Washington D.C.

Simini, F., y otros (2025). Human mobility is well described by closed-form gravity-like models learned automatically from data. Nature Communications, 16, 1234. https://doi.org/10.1038/s41467-025-56495-5 [SOSPECHOSA: nº de artículo inusual; contenido contradice el uso en §2.4]

UNHCR (2023). Somalia: Displacement, Land and Property Issues in Urban Settings. ACNUR. [NO CITADA]

UNHCR (2024). No Escape: On the Frontlines of Climate Change, Conflict and Forced Displacement. ACNUR, Ginebra. https://www.unhcr.org/publications/no-escape-frontlines-climate-change-conflict-and-forced-displacement

Wang, C., y otros (2025). Towards better human mobility prediction with fine-grained activity-based mobility model. EPJ Data Science, 14, 3. https://doi.org/10.1140/epjds/s13688-024-00528-4 [NO CITADA]

World Bank (2021). Groundswell Part 2: Acting on Internal Climate Migration. Banco Mundial, Washington D.C.
