**MODELAMIENTO DE PATRONES DE MOVILIDAD HUMANA**

**EN SITUACIONES DE EMERGENCIA**

*El caso de Somalia*

**Jerson A. Achicanoy**

*Tesis doctoral en Ciencia de Datos*

**Posibles revistas de publicación para artículo:**

[International Journal of Disaster Risk Reduction](https://www.sciencedirect.com/journal/international-journal-of-disaster-risk-reduction)

[Computers, Environment and Urban Systems](https://www.sciencedirect.com/journal/computers-environment-and-urban-systems)

# 1. Introducción

En las últimas décadas, el estudio de cómo y por qué las personas se desplazan —en particular durante crisis y emergencias climáticas— ha suscitado un interés creciente tanto en la academia como entre quienes toman decisiones de política pública. A medida que eventos climáticos extremos como huracanes, sequías e inundaciones se vuelven más frecuentes e intensos, comprender los factores que llevan a las personas a abandonar sus hogares ha dejado de ser un ejercicio meramente teórico: se ha convertido en una necesidad urgente. Estos desastres no son solo datos o titulares; son eventos reales que desarticulan vidas, deterioran economías locales y ponen a prueba la resiliencia de comunidades enteras (Black et al., 2011). Por ello, estudiar la movilidad humana en contextos de crisis no es solo académicamente relevante, sino esencial para mejorar la preparación y la respuesta ante emergencias. Si logramos anticipar cómo reaccionan las personas frente a un desastre, podemos acompañarlas mejor, reducir las disrupciones y contribuir a una recuperación más ágil (World Bank, 2021).

Sin embargo, a pesar de avances importantes, persisten vacíos significativos en la literatura. La mayor parte de la investigación existente se limita a describir eventos individuales o a examinar un único factor a la vez (Pulitzer Center, 2020). Sin modelos integrales que consideren simultáneamente variables ambientales, económicas y sociales, los pronósticos siguen siendo imprecisos. Existe, por tanto, una necesidad apremiante de enfoques innovadores que capturen la complejidad real de los procesos migratorios.

Este estudio busca construir un modelo predictivo que integre datos históricos de migración con diversos factores contextuales para anticipar los patrones de movilidad humana durante emergencias climáticas y crisis sociales. A través del uso de datos secundarios a gran escala y herramientas de aprendizaje automático, se identificarán las variables clave y se someterán a prueba rigurosa las predicciones generadas. El objetivo no es únicamente contribuir al conocimiento académico, sino también dotar a quienes diseñan políticas públicas de instrumentos prácticos para gestionar las emergencias de manera más anticipatoria y eficaz.

El presente documento se organiza de la siguiente manera: el Capítulo 2 presenta el marco teórico y los antecedentes sobre movilidad humana en contextos de emergencia y el caso específico de Somalia; el Capítulo 3 desarrolla el planteamiento del problema y las preguntas de investigación; el Capítulo 4 detalla la metodología propuesta; el Capítulo 5 anticipa los resultados esperados; y el Capítulo 6 discute las implicaciones para la investigación y la práctica humanitaria.

## 1.1 La magnitud del desplazamiento inducido por el clima

La migración inducida por el clima va mucho más allá de una preocupación emergente: es ya un desafío global de gran envergadura. Cada año, millones de personas son desplazadas por desastres ambientales, y las cifras no cesan de crecer. El Banco Mundial proyecta que, para 2050, hasta 216 millones de personas podrían verse obligadas a desplazarse dentro de sus propios países, con mayor concentración en regiones que ya enfrentan condiciones de alta vulnerabilidad, como África Subsahariana, Asia Meridional y América Latina (World Bank, 2021). Estas cifras representan familias que pierden sus hogares, comunidades que pugnan por recursos escasos y ciudades desbordadas por flujos masivos y repentinos de personas.

Comprender plenamente esta magnitud no se limita a contabilizar a las personas desplazadas; exige un conocimiento profundo de sus condiciones y necesidades, suficientemente preciso como para diseñar intervenciones que atiendan la crisis inmediata y sienten las bases para una resiliencia de largo plazo.

## 1.2 Vacíos en los modelos tradicionales de migración

Los modelos tradicionales de migración suelen pasar por alto la complejidad inherente al desplazamiento inducido por el clima. Tienden a privilegiar determinantes económicos o sociales —como las oportunidades de empleo o la estabilidad política— mientras descuidan los factores ambientales (Black et al., 2011). Ignorar estos detonantes produce modelos peligrosamente incompletos, que derivan en respuestas tardías o insuficientes. Cuando las políticas se basan en estos pronósticos deficientes, las comunidades que enfrentan presiones ambientales quedan sin el apoyo adecuado en el momento en que más lo necesitan.

## 1.3 La movilidad humana en emergencias como sistema complejo

Uno de los principales desafíos analíticos es que las decisiones de movilidad en situaciones de emergencia raramente obedecen a una causa única. Por el contrario, el desplazamiento emerge de la interacción de múltiples factores:

- **Características de la amenaza:** intensidad, duración, velocidad de aparición (súbita vs. de evolución lenta), alcance espacial e impactos en cascada (por ejemplo, inundaciones → falla de infraestructura → riesgos para la salud).

- **Exposición:** asentamientos en llanuras aluviales o zonas costeras, calidad de la vivienda, densidad urbana y ubicación de infraestructuras.

- **Vulnerabilidad y capacidad adaptativa:** pobreza, desigualdad, calidad de la gobernanza, acceso a ahorros o crédito, restricciones a la movilidad y redes sociales.

- **Limitaciones y poblaciones 'atrapadas':** algunos hogares enfrentan riesgos extremos pero no pueden desplazarse debido a barreras económicas, legales, de salud o sociales —un tema central en los estudios sobre movilidad climática—.

Las perspectivas clásicas sobre migración —como el modelo de factores de atracción y expulsión (push-pull)— ofrecen una intuición útil, pero resultan demasiado lineales cuando se aplican a contextos de emergencia. El informe Foresight subrayó que el cambio ambiental opera frecuentemente a través de canales económicos, políticos y demográficos, y que los resultados migratorios dependen de combinaciones contextualmente específicas de factores, más que de una única causa climática (Foresight, 2011). Esto motiva el desarrollo de modelos capaces de representar relaciones no lineales, efectos de interacción, dependencia espacial y dinámicas temporales con efectos rezagados.

## 1.4 El rol de las tecnologías avanzadas en la predicción de la migración

El análisis de datos y el aprendizaje automático permiten profundizar en los complejos patrones migratorios influenciados por múltiples factores interrelacionados. Algoritmos como las redes neuronales o los árboles de decisión pueden analizar simultáneamente variaciones climáticas en tiempo real y tendencias económicas, revelando patrones intrincados en los movimientos poblacionales. La posibilidad de anticipar incrementos en los flujos migratorios tras inundaciones o sequías severas es ya una alternativa técnicamente viable (Foresight, 2011). Al aprovechar estas tecnologías, los modelos predictivos pueden adaptarse con agilidad y ofrecer perspectivas precisas y oportunas que los tomadores de decisiones necesitan con urgencia.

## 1.5 La necesidad de herramientas predictivas para la toma de decisiones

Los tomadores de decisiones necesitan instrumentos predictivos precisos para garantizar que los recursos lleguen exactamente donde más se necesitan. La OIM subraya que los enfoques basados en datos son fundamentales: los modelos predictivos pueden identificar zonas de alto riesgo, proyectar posibles desplazamientos y orientar la planificación de la asistencia humanitaria (IOM, 2020). Cuando los modelos integran variables ambientales, sociales y económicas, los responsables de política pública obtienen una visión más completa para decidir dónde establecer albergues de emergencia, cómo apoyar a las comunidades receptoras y qué estrategias adoptar para fortalecer la resiliencia de largo plazo.

# 2. Marco teórico y antecedentes

## 2.1 Movilidad humana: definición y alcance conceptual

La movilidad humana es un fenómeno multidimensional que abarca un espectro amplio de movimientos de población: desde el desplazamiento forzado interno y la migración internacional, hasta la movilidad estacional, circular y transfronteriza. En el marco conceptual de la Organización Internacional para las Migraciones (OIM), la movilidad humana comprende cualquier movimiento de personas independientemente de su duración, composición y causas, incluyendo la migración de refugiados, personas desplazadas, migrantes económicos y personas que se movilizan por reagrupamiento familiar o razones de adaptación (IOM, 2019).

Para los propósitos de esta investigación, el foco se sitúa en la movilidad de emergencia: aquella que ocurre como respuesta directa o indirecta a shocks climáticos agudos o eventos de crisis sostenidos que deterioran las condiciones de habitabilidad, los medios de vida y la seguridad física de una población. Es pertinente distinguir entre el desplazamiento forzado —donde la decisión de moverse está dictada por la imposibilidad de quedarse— y la migración adaptativa —donde la movilidad constituye una estrategia deliberada de resiliencia frente a presiones ambientales progresivas (Black et al., 2011; Foresight, 2011).

Esta distinción tiene implicaciones metodológicas profundas. Mientras que la migración adaptativa puede modelarse con variables de largo plazo —tendencias climáticas, degradación de suelos, inseguridad alimentaria estructural—, el desplazamiento forzado agudo exige modelos capaces de capturar señales de corto plazo, umbrales críticos y dinámicas no lineales (Rigaud et al., 2018). Ambos tipos de movilidad coexisten en Somalia, lo que subraya la necesidad de marcos de modelamiento integrados.

## 2.2 Teorías y modelos explicativos de la migración

Las teorías clásicas de la migración ofrecen un punto de partida útil, aunque insuficiente para capturar la complejidad de los contextos de emergencia. El modelo de factores de atracción y expulsión (push-pull), propuesto originalmente por Lee (1966), postula que la decisión migratoria resulta de la ponderación de condiciones desfavorables en el origen frente a condiciones atractivas en el destino. Sin embargo, esta aproximación asume racionalidad plena, información perfecta y ausencia de barreras, supuestos que rara vez se cumplen en contextos de crisis (Massey et al., 1993).

La teoría de la nueva economía de la migración laboral (NELM) amplía este marco al incorporar la dimensión colectiva y familiar de la decisión migratoria, reconociendo que los hogares diversifican estratégicamente sus fuentes de ingreso mediante la migración de algunos de sus miembros. Esta perspectiva es especialmente relevante en economías pastorales y agrícolas como la somalí, donde la movilidad estacional del ganado y de las personas constituye un mecanismo histórico de gestión del riesgo climático (Findley, 1994; Massey et al., 1993).

El informe Foresight (2011) representó un hito conceptual al desafiar la linealidad del vínculo clima-migración, argumentando que el cambio climático opera como un multiplicador de vulnerabilidades existentes: no produce migración directamente, sino que interactúa con factores económicos, políticos, demográficos e institucionales para hacer más o menos probable que las personas se muevan. Este enfoque abrió la puerta a modelos multivariados que reconocen la existencia de poblaciones atrapadas (trapped populations) —aquellas que, pese a estar en riesgo extremo, no pueden desplazarse debido a barreras financieras, físicas, legales o sociales—.

Más recientemente, el enfoque de sistemas complejos ha ganado terreno en los estudios de movilidad humana. Desde esta perspectiva, el desplazamiento emerge de múltiples factores en interacción no lineal: la severidad del shock climático, la vulnerabilidad estructural del hogar, la calidad de la gobernanza local, la accesibilidad de las rutas de evacuación y la presencia de redes sociales en potenciales destinos (Niva et al., 2021; Garip, 2025). Esta complejidad requiere herramientas analíticas capaces de modelar interacciones, umbrales y dependencias espaciotemporales, lo que ha impulsado el interés por el aprendizaje automático aplicado a la predicción de flujos migratorios.

## 2.3 Shocks climáticos y movilidad: tipología y mecanismos

La relación entre cambio climático y movilidad humana opera a través de dos grandes tipologías de eventos que se diferencian en escala temporal, mecanismos causales y tipo de respuesta poblacional.

**Los shocks de aparición súbita (rapid-onset hazards)** —inundaciones, ciclones tropicales, deslizamientos de tierra— generan desplazamientos abruptos, masivos y de corta duración. En Somalia, las inundaciones ribereñas de los ríos Shabelle y Juba son el ejemplo más recurrente: cada temporada de lluvias produce flujos de desplazados espacialmente localizados pero temporalmente predecibles (Momeni & Bircan, 2024). El episodio de noviembre de 2023 afectó a más de 2,4 millones de personas y desplazó a cerca de un millón en 36 distritos (Abdirahman et al., 2024).

**Los estresores de evolución lenta (slow-onset stressors)** —sequías prolongadas, degradación de suelos, escasez crónica de agua— operan con horizontes temporales más largos y producen presiones acumulativas que erosionan gradualmente los medios de vida y la resiliencia de los hogares. Entre 1990 y 2020, Somalia registró más de 12 episodios de sequía severa que generaron dos hambrunas (1991-92 y 2011) y múltiples crisis de desplazamiento masivo (Momeni & Bircan, 2024). La sequía del Cuerno de África entre 2020 y 2023 —resultado de cinco estaciones consecutivas por debajo de la media— situó a más de 6,1 millones de personas en condición de crisis alimentaria o peor (FEWSNET/FSNAU/IPC, 2022).

Un elemento crítico en la literatura reciente es el reconocimiento del nexo clima-conflicto como tercer eje explicativo de la movilidad en contextos frágiles. En Somalia, la escasez de recursos naturales exacerba las disputas por tierra y agua entre comunidades pastorales y agrícolas, y Al-Shabaab ha explotado sistemáticamente las condiciones de escasez hídrica como mecanismo de control territorial (International Crisis Group, 2025). Comprender el desplazamiento en Somalia requiere modelar no solo la señal climática sino también la señal de seguridad y su interacción.

## 2.4 Ciencia de datos y aprendizaje automático aplicados a la predicción de movilidad

El uso de métodos computacionales para modelar y predecir la movilidad humana ha experimentado una expansión acelerada en la última década. Sin embargo, la predicción en situaciones de desastre presenta desafíos fundamentalmente distintos a la movilidad en condiciones de normalidad. Una revisión sistemática reciente sobre aprendizaje automático para movilidad en desastres (Malekzadeh & Long, 2025) identificó que el campo está subexplorado y limitado por la escasez de datos de entrenamiento representativos y la dificultad de transferir modelos entre contextos. Esta limitación es especialmente aguda en estados frágiles con capacidades estadísticas limitadas como Somalia.

Los modelos de gravedad y radiación han sido ampliamente utilizados para estimar flujos migratorios, pero no capturan la heterogeneidad de los determinantes del desplazamiento de emergencia ni las dinámicas temporales asociadas a shocks climáticos (Simini et al., 2025). La introducción de modelos de ensamble —random forests y gradient boosting— ha permitido incorporar múltiples predictores y capturar relaciones no lineales. Niva et al. (2021) demostraron que un modelo de bosque aleatorio calibrado con variables de capacidad adaptativa, estrés ambiental y factores políticos superaba a los modelos econométricos convencionales en la explicación de patrones de migración neta a escala global.

La integración de datos de teledetección —imágenes satelitales, NDVI, mapas de cobertura del suelo y estimaciones de humedad— ha abierto nuevas posibilidades para la generación de indicadores a escala subdistrital, particularmente valiosos donde las estadísticas administrativas son deficientes. Momeni y Bircan (2024) aplicaron la arquitectura U-Net entrenada con imágenes Sentinel-2 para producir mapas de cambio de cobertura asociados a eventos de sequía e inundación en Somalia, demostrando correlación significativa con los flujos de desplazados registrados por el DTM-OIM.

En el ámbito de la analítica humanitaria, Pham y Luengo-Oroz (2023) encontraron que en regiones de baja densidad de Somalia los modelos naïve superaban a los de ML, mientras que en regiones de alta densidad como Banadir el ML ofrecía ventajas claras. Este hallazgo subraya la importancia de considerar la heterogeneidad espacial en el diseño y evaluación de los modelos predictivos.

# 3. Antecedentes: Somalia como caso de estudio

## 3.1 Perfil de vulnerabilidad climática y humanitaria

Somalia representa uno de los contextos de mayor vulnerabilidad climática a escala global. Según el índice ND-GAIN, el país se sitúa de manera consistente entre los estados con mayor exposición y menor capacidad adaptativa del mundo, combinando una alta dependencia de la agricultura y el pastoralismo de secano con instituciones frágiles, gobernanza debilitada por décadas de conflicto y una infraestructura básica severamente deteriorada. El Banco Mundial clasifica a Somalia entre los países más empobrecidos del mundo —con aproximadamente el 70% de su población viviendo con menos de dos dólares diarios—, y la ACNUR lo sitúa entre los diez países con mayor número de personas en situación de desplazamiento (Momeni & Bircan, 2024).

El régimen climático somalí se caracteriza por dos estaciones de lluvias —Gu (marzo-mayo) y Deyr (octubre-diciembre)— y una variabilidad interanual muy elevada, fuertemente modulada por los ciclos ENSO. Las temperaturas medias han aumentado aproximadamente 1,5°C desde 1990 y las proyecciones para 2050 apuntan a un incremento adicional de entre 1,5°C y 2,8°C, acompañado de mayor irregularidad e intensidad de los eventos de precipitación (ICRC, 2021; RCCC-Climate Centre, 2024). Este patrón genera una paradoja hidrometeorológica característica del Cuerno de África: períodos de sequía severa interrumpidos por eventos de precipitación extrema que producen inundaciones repentinas, con consecuencias devastadoras sobre comunidades ya debilitadas por la escasez anterior.

A diciembre de 2023, Somalia registraba aproximadamente 4 millones de personas en situación de desplazamiento interno —una cifra que ha fluctuado al alza a lo largo de la última década—, con el país figurando como el quinto del mundo en número de nuevos desplazamientos internos por desastres en 2023, con 2 millones de nuevos eventos (IDMC, 2024).

## 3.2 Shocks climáticos recientes y patrones de desplazamiento

El período 2020-2023 configuró el episodio de sequía más severo registrado en Somalia en cuatro décadas. Cinco estaciones consecutivas de lluvias por debajo de la media produjeron pérdidas masivas de ganado y cosechas, colapso de los medios de vida pastorales y agropastorales, y un incremento sostenido en los flujos de personas desplazadas hacia centros urbanos y periurbanos. En el punto álgido de la crisis (primer trimestre de 2023), más de 6 millones de personas —el 38% de la población— se encontraban en condición de Crisis (IPC Fase 3) o superior (FEWSNET/FSNAU/IPC, 2022; ReliefWeb, 2023).

La ciudad de Baidoa ejemplifica la dinámica urbana del desplazamiento climático somalí. Durante la sequía de 2022, recibió más de 500.000 personas desplazadas en sus asentamientos periféricos, desbordando la capacidad de los servicios municipales y generando tensiones sobre tierra, agua y saneamiento entre comunidades desplazadas y de acogida (Abdi et al., 2025). Las inundaciones de noviembre de 2023, por su parte, afectaron a 2,4 millones de personas en 36 distritos y desplazaron a cerca de un millón, constituyendo uno de los peores desastres hídricos registrados en la historia del país (Abdirahman et al., 2024).

El DTM-OIM en Somalia ha acumulado una base de datos extraordinaria sobre flujos de desplazados internos, desglosados por causa —sequía, inundación, conflicto— y por distrito de origen y destino, con registros mensuales desde 2015. Esta infraestructura de datos es una de las más robustas disponibles para cualquier contexto de desplazamiento en el mundo en desarrollo, y constituye el principal activo para el modelamiento predictivo propuesto en esta investigación. Las proyecciones del DTM para el segundo trimestre de 2025 estiman 230.595 desplazamientos adicionales, con el 69% atribuidos a sequía y el 31% a conflicto (DTM-OIM, 2025).

## 3.3 El nexo clima-conflicto y sus implicaciones para el modelamiento

Uno de los rasgos distintivos del contexto somalí es la imposibilidad de disociar el desplazamiento climático del desplazamiento por conflicto. Somalia lleva más de tres décadas en un estado de inseguridad severa, con Al-Shabaab controlando amplias zonas rurales del centro y sur del país. La interacción entre shocks climáticos y conflicto armado opera en ambas direcciones: la escasez de recursos naturales exacerba la competencia entre grupos y alimenta el reclutamiento en milicias; a su vez, el conflicto limita la capacidad de las comunidades para migrar, diversificar medios de vida o acceder a asistencia humanitaria (UNHCR, 2024; International Crisis Group, 2025).

Abdi et al. (2025) documentan que en las zonas controladas por Al-Shabaab, la decisión de desplazarse durante la sequía de 2022 no dependía únicamente de la intensidad del shock climático, sino de la evaluación del riesgo de represalia por abandonar el territorio del grupo. Este hallazgo tiene implicaciones directas para el diseño de los modelos: las variables de conflicto y control territorial no pueden tratarse como ruido o simple variable de control, sino como determinantes de primer orden de los patrones de movilidad.

La evidencia disponible señala también el fenómeno de la urbanización forzada como resultado de largo plazo de los ciclos de desplazamiento. Según el Norwegian Refugee Council (NRC), la tasa de urbanización en Somalia es una de las más altas de África —impulsada no por el crecimiento económico sino por el desplazamiento acumulado—, y una proporción significativa de los desplazados lleva más de una década en esa condición, sin retorno viable a sus comunidades de origen (NRC/DRC, 2021; IOM, 2023).

## 3.4 Estado del arte en el modelamiento de movilidad para Somalia

La producción académica específicamente orientada al modelamiento cuantitativo de la movilidad en Somalia ha crecido significativamente en los últimos años, aunque sigue siendo reducida en relación con la magnitud y complejidad del fenómeno. Los estudios existentes se agrupan en tres líneas metodológicas principales.

La primera línea corresponde a los modelos econométricos de series de tiempo. Mohamed et al. (2025), en un estudio publicado en Frontiers in Climate, aplicaron un modelo ARDL para explorar las relaciones de largo y corto plazo entre precipitación, temperatura y migración neta en Somalia para el período 1990-2022. Sus resultados confirman una relación positiva entre precipitación y reducción de las presiones migratorias, aunque la magnitud del efecto no alcanza significancia estadística, lo que los autores atribuyen a la alta variabilidad del fenómeno y a la intermitencia de los registros en contextos de fragilidad estatal.

La segunda línea emplea técnicas de teledetección y análisis geoespacial. El estudio de Momeni y Bircan (2024), publicado en PLOS ONE, utilizó imágenes Sentinel-1 y Sentinel-2 para entrenar modelos de segmentación semántica (U-Net) que generan mapas de cambio de cobertura asociados a eventos de inundación y sequía en 29 distritos entre 2016 y 2019. Los resultados evidencian que la sequía produce desplazamientos geográficamente difusos y temporalmente rezagados, mientras que las inundaciones generan desplazamientos localizados y prácticamente sincrónicos con el evento.

La tercera línea aplica modelos de red y aprendizaje automático. Dirie et al. (2024), publicados en Global Environmental Change, modelaron los patrones de red del desplazamiento interno identificando que los flujos siguen una lógica de cascada convergente hacia nodos clave —Mogadiscio/Banadir, Baidoa y Kismayo—. Kyriazi (2018) fue pionero en la aplicación de ML al desplazamiento somalí, encontrando que los factores de conflicto eran los determinantes más fuertes hacia Banadir, mientras que el clima adquiría mayor peso en regiones con menor intensidad de conflicto.

Estas contribuciones dejan abiertas tres brechas relevantes para esta investigación: (i) ningún estudio ha construido un modelo predictivo multi-riesgo que integre señales de sequía, inundación y conflicto con horizonte prospectivo; (ii) la mayoría de los modelos agregan los datos a nivel regional, sin explotar la granularidad distrital disponible en el DTM-OIM; y (iii) la dimensión de equidad del error de predicción no ha sido abordada en ninguno de los estudios revisados. Estas brechas constituyen la justificación específica de la presente tesis.

# 4. Planteamiento del problema

A pesar de la urgencia del fenómeno, muchos enfoques operacionales y académicos sobre movilidad en emergencias continúan enfrentando limitaciones sustanciales:

- Fragmentación de los factores determinantes: los elementos ambientales, sociales y económicos suelen modelarse de forma independiente, lo que reduce tanto el poder explicativo como el predictivo.

- Problemas de generalización entre eventos: los modelos calibrados para un tipo específico de amenaza o para una región determinada no se transfieren de manera confiable a otros contextos.

- Orientación predominantemente descriptiva: gran parte de los estudios sigue siendo retrospectiva, lo cual tiene valor científico pero resulta insuficiente para la gobernanza anticipatoria.

- Limitaciones y sesgos en los datos: la información sobre desplazamiento puede ser incompleta, estar desfasada, ser inconsistente entre países o estar sesgada hacia las crisis más visibles.

**Problema central:** *los gobiernos y los actores humanitarios requieren modelos que puedan anticipar la movilidad en contextos de crisis con suficiente precisión, interpretabilidad y robustez para respaldar decisiones concretas. Sin embargo, los flujos de modelamiento existentes frecuentemente no integran factores heterogéneos, no cuantifican la incertidumbre de manera apropiada ni logran generalizarse entre contextos.*

## 4.1 Objetivo general y objetivos específicos

**Objetivo general:** desarrollar y evaluar modelos predictivos basados en datos para el análisis de patrones de movilidad humana durante emergencias climáticas y situaciones de crisis en Somalia, integrando indicadores de amenazas ambientales con variables socioeconómicas, de infraestructura y de gobernanza, con miras a producir pronósticos que apoyen la planificación anticipatoria.

**Objetivos específicos:**

1.  O1 — Integración de datos: construir un conjunto de datos vinculado por eventos y regiones que articule señales de amenaza (extremos meteorológicos e hidrológicos), indicadores de exposición y vulnerabilidad, y resultados de movilidad (desplazamiento interno, flujos, proxies migratorios).

2.  O2 — Ingeniería de características: construir variables espaciotemporales que capturen umbrales, anomalías, estructura de rezagos y efectos de interacción (amenaza × pobreza; amenaza × accesibilidad vial; amenaza × intensidad de conflicto).

3.  O3 — Desarrollo de modelos: entrenar y comparar múltiples familias de modelos (conjuntos de árboles, modelos probabilísticos espaciotemporales, aprendizaje profundo), con estrategias explícitas para abordar la no estacionariedad y el desplazamiento de dominio.

4.  O4 — Evaluación orientada a la toma de decisiones: evaluar el desempeño mediante métricas alineadas con las necesidades operacionales (recall de zonas críticas, calibración, pérdida sensible al costo, cuantificación de la incertidumbre).

5.  O5 — Interpretabilidad y equidad: identificar los predictores clave y evaluar si los errores del modelo perjudican sistemáticamente a grupos o regiones específicas (zonas rurales pobres, asentamientos informales, áreas de conflicto).

6.  O6 — Traducción a política pública: demostrar cómo los pronósticos pueden apoyar la acción anticipatoria, en coherencia con los marcos de reducción del riesgo de desastres.

## 4.2 Preguntas de investigación e hipótesis de trabajo

**PI1.** ¿Cuáles son las variables ambientales, socioeconómicas e infraestructurales más predictivas de la movilidad inducida por crisis en Somalia, considerando múltiples tipos de amenazas?

***H1:** La intensidad de la amenaza por sí sola resulta insuficiente; los modelos que incorporan indicadores de vulnerabilidad, acceso y conflicto mejoran significativamente el desempeño predictivo.*

**PI2.** ¿En qué medida difieren las respuestas de movilidad ante amenazas de aparición súbita (inundaciones) frente a estresores de evolución lenta (sequía)?

***H2:** Las inundaciones generan picos de desplazamiento más pronunciados a corto plazo; las sequías se capturan mejor mediante características rezagadas y proxies de medios de vida.*

**PI3.** ¿En qué medida logran los modelos generalizar entre regiones, eventos y períodos de tiempo distintos dentro de Somalia?

***H3:** La validación con conciencia de dominio (leave-one-event-out / leave-one-region-out) revelará caídas en el desempeño respecto a las particiones aleatorias; el modelamiento jerárquico mejora la robustez.*

**PI4.** ¿Pueden los pronósticos probabilísticos y con intervalos calibrados mejorar la utilidad para la toma de decisiones operacionales en comparación con los pronósticos puntuales?

***H4:** La incertidumbre calibrada mejora las decisiones de asignación de recursos, incluso cuando la precisión puntual es similar entre modelos.*

# 5. Metodología

> **✎ NOTA DEL AUTOR:** *Este capítulo está en construcción. A continuación se estructura lo que debería ir en cada sección, con indicaciones de lo que necesito desarrollar, las decisiones que debo tomar y los elementos que debo documentar con mayor precisión.*

## 5.1 Diseño general de la investigación

Esta investigación adopta un diseño cuantitativo, longitudinal y de naturaleza predictiva. El enfoque metodológico combina técnicas de ciencia de datos —ingeniería de características, aprendizaje automático supervisado y evaluación de modelos— con principios del análisis geoespacial y la econometría de datos de panel, aplicados al contexto específico de Somalia como caso de estudio.

> **✎ NOTA DEL AUTOR:** *Aquí debo precisar el tipo de diseño de investigación: ¿es un diseño de estudio de caso único (Somalia) con análisis longitudinal, o hay algún componente comparativo (por ejemplo, comparar con Etiopía o Kenia como contextos de referencia)? También debo justificar por qué Somalia es suficiente como caso único dado el volumen de datos disponibles (DTM mensual por distrito desde 2015).*

## 5.2 Fuentes de datos y proceso de integración

El estudio utilizará fuentes de datos secundarias provenientes de organismos internacionales, plataformas de monitoreo humanitario y servicios de observación de la Tierra. Las fuentes principales incluyen:

- **DTM-OIM Somalia:** base de datos de desplazamiento interno mensual a nivel distrital desde 2015, con registro de causa (sequía, inundación, conflicto), origen y destino. Es la variable dependiente principal del modelo.

- **CHIRPS / PERSIANN / ERA5:** datos de precipitación en cuadrícula de alta resolución (~5 km) para el cálculo de anomalías, índices de sequía (SPI, SPEI) y señales de eventos extremos.

- **MODIS / Sentinel-2 / Landsat:** imágenes satelitales para derivar el índice NDVI (proxy de vegetación y productividad agropastoral), mapas de inundación y cobertura del suelo.

- **ACLED (Armed Conflict Location & Event Data):** eventos de conflicto georeferenciados a nivel distrital, incluyendo tipo de evento, actores, fatalidades e intensidad.

- **FEWSNET / IPC / FSNAU:** clasificaciones de seguridad alimentaria trimestrales por distrito (IPC Fases 1-5), que funcionan como proxy integrador de la vulnerabilidad socioeconómica y del impacto acumulado de los shocks.

- **WorldPop / GHSL:** estimaciones de población a resolución subdistrital y datos de asentamientos humanos.

- **OSM / REACH:** datos de accesibilidad vial y distancia a mercados o centros de servicio, relevantes para modelar las restricciones a la movilidad.

> **✎ NOTA DEL AUTOR:** *Aquí debo detallar el protocolo de integración de datos: (a) la unidad espacial de análisis —¿nivel distrital (n≈74) o nivel de gobernación (n=18)?—, que determinará la granularidad y el tamaño efectivo del conjunto de datos; (b) el horizonte temporal —2015-2024 a frecuencia mensual—; (c) el procedimiento de armonización de proyecciones y resoluciones espaciales (remuestreo a grid común, zonificación estadística); y (d) la estrategia para imputar datos faltantes, que son frecuentes en distritos con acceso humanitario restringido por el conflicto.*

## 5.3 Ingeniería de características

A partir de las fuentes descritas, se construirán variables explicativas agrupadas en cuatro dimensiones:

- **Señales de amenaza:** SPI-1, SPI-3, SPI-6 (sequía acumulada a 1, 3 y 6 meses), anomalía de NDVI respecto a la media histórica estacional, área inundada derivada de imágenes SAR, temperatura máxima mensual.

- **Exposición y vulnerabilidad:** densidad poblacional, proporción de población en asentamientos informales, clasificación IPC, índice de dependencia de la agricultura/pastoralismo, accesibilidad vial (tiempo de viaje al centro urbano más cercano).

- **Señal de conflicto:** número de eventos de conflicto en el distrito en el mes t y en los 3 meses anteriores, fatalidades por 100.000 habitantes, presencia de Al-Shabaab (variable binaria por distrito-mes basada en ACLED).

- **Características espaciotemporales:** rezagos de la variable dependiente (número de desplazados t-1, t-2, t-3), efectos de vecindad espacial (media ponderada del desplazamiento en distritos adyacentes), interacciones (SPI × IPC; área inundada × densidad poblacional).

> **✎ NOTA DEL AUTOR:** *Aquí debo tomar decisiones críticas de diseño: (1) ¿Cómo defino el umbral de 'evento de inundación' para construir la variable binaria de amenaza? ¿Por cuantil del área inundada, por percentil histórico? (2) ¿Incluyo una variable de rezago de desplazamiento como predictor para capturar la inercia del proceso? Esto mejora el desempeño in-sample pero puede introducir data leakage si no se maneja con cuidado. (3) ¿Construyo índices compuestos de vulnerabilidad o dejo las variables originales para que el modelo aprenda los pesos? La segunda opción es más flexible pero requiere más datos de entrenamiento.*

## 5.4 Modelos propuestos

Se entrenará y comparará un conjunto de modelos que cubren distintos niveles de complejidad y distintos supuestos sobre la estructura de los datos:

- **Línea de base:** modelo naïve (media histórica por distrito-mes), regresión lineal multivariada, modelo de gravedad espacial.

- **Modelos de ensamble de árboles:** Random Forest y XGBoost/LightGBM, que permiten capturar relaciones no lineales e interacciones sin especificación a priori.

- **Modelos espaciotemporales probabilísticos:** modelos de efectos mixtos con estructura de correlación espacial (INLA/BYM), que producen intervalos de credibilidad y permiten incorporar dependencia espacial explícita.

- **Modelos de aprendizaje profundo (si los datos lo justifican):** LSTM o Temporal Fusion Transformer para capturar dinámicas temporales complejas y efectos de rezago de largo alcance.

> **✎ NOTA DEL AUTOR:** *Aquí debo justificar la selección final de modelos en función del tamaño del conjunto de datos. Con ~74 distritos × ~120 meses = ~8.880 observaciones, algunos modelos de deep learning podrían estar sobreparametrizados. Debo analizar si tiene sentido el aprendizaje profundo o si es más honesto y robusto mantenerme en los modelos de ensamble con regularización. También debo definir si el problema es de regresión (predecir número de desplazados) o clasificación (predecir si el desplazamiento supera un umbral crítico), lo que tiene implicaciones importantes para las métricas de evaluación.*

## 5.5 Estrategia de validación

La validación seguirá una estrategia de evaluación orientada a la decisión (decision-oriented evaluation), que va más allá de las métricas de error convencionales. Se utilizarán tres esquemas de validación cruzada:

- **Validación temporal (walk-forward):** entrenamiento en t=2015-2021, validación en t=2022-2024, para evaluar la capacidad predictiva fuera de la muestra en el período más reciente.

- **Validación espacial (leave-one-region-out):** exclusión sucesiva de cada gobernación del conjunto de entrenamiento para evaluar la generalización espacial.

- **Validación por evento (leave-one-event-out):** exclusión de los períodos correspondientes a eventos extremos específicos (sequía 2022, inundaciones 2023) para evaluar la robustez ante shocks infrecuentes.

> **✎ NOTA DEL AUTOR:** *Aquí debo definir con precisión las métricas de evaluación. Para la toma de decisiones humanitarias, el recall de zonas críticas (¿qué porcentaje de los distritos con desplazamiento mayor que X se identifica correctamente?) es más relevante que el RMSE global. Debo construir una función de pérdida asimétrica que penalice más el falso negativo (no predecir un desplazamiento real) que el falso positivo. También debo documentar la calibración de las predicciones probabilísticas con diagramas de fiabilidad (reliability diagrams).*

## 5.6 Interpretabilidad y análisis de equidad

Para garantizar que los modelos sean comprensibles y éticamente responsables, se aplicarán técnicas de interpretabilidad post-hoc:

- **SHAP (SHapley Additive exPlanations):** para cuantificar la contribución de cada variable a las predicciones individuales y globales, e identificar los predictores de mayor peso por tipo de shock y región.

- **Análisis de dependencia parcial (PDP/ICE):** para visualizar las relaciones no lineales entre las variables clave y la variable dependiente.

- **Análisis de equidad del error:** descomposición del error de predicción por quartil de pobreza, por tipo de zona (urbana/rural/periurbana) y por zona de control territorial (Al-Shabaab vs. gobierno federal), para detectar si el modelo produce errores sistemáticamente mayores para poblaciones ya en desventaja.

> **✎ NOTA DEL AUTOR:** *Aquí debo revisar la literatura sobre algorithmic fairness aplicada a contextos humanitarios, que es muy escasa. Algunos trabajos recientes de UN Global Pulse y del Alan Turing Institute son relevantes. También debo definir qué entiendo por 'equidad' en este contexto: ¿error predictivo igual entre regiones? ¿Igual recall en zonas de alta vulnerabilidad? Este es un aporte genuinamente novedoso que puede diferenciar la tesis.*

# 6. Resultados esperados y discusión

> **✎ NOTA DEL AUTOR:** *Este capítulo se redactará una vez ejecutados los modelos. A continuación se estructura lo que anticipo presentar y las decisiones de análisis que debo tomar.*

## 6.1 Resultados esperados del modelamiento

Se anticipa que los modelos de ensamble de árboles (XGBoost / Random Forest) superarán a los modelos de línea de base en las métricas de recall de zonas críticas, especialmente en regiones con alta variabilidad climática y baja intensidad de conflicto. Los modelos espaciotemporales probabilísticos ofrecerán intervalos de predicción más calibrados, con mayor utilidad para la asignación de recursos humanitarios bajo incertidumbre.

Se espera confirmar que los factores de conflicto —medidos por eventos ACLED y presencia de Al-Shabaab— son los predictores dominantes en el sur y centro del país, mientras que las señales de sequía (SPI-3 y SPI-6 rezagados 1-2 meses) dominan en las regiones del centro-norte con menor intensidad de conflicto. Las inundaciones, capturadas a través del área inundada derivada de SAR, se anticipan como el predictor de mayor peso inmediato en los distritos ribereños de las cuencas del Juba y Shabelle.

> **✎ NOTA DEL AUTOR:** *Aquí debo planificar la presentación de resultados con mapas coropléticos del error de predicción por distrito, gráficos SHAP por tipo de shock y región, y tablas comparativas del desempeño entre modelos. También debo decidir si presento los resultados para la variable continua (número de desplazados) o si los transformo en una clasificación por umbrales (bajo/medio/alto/crítico) más alineada con los sistemas de alerta temprana operacionales.*

## 6.2 Implicaciones para la investigación

Esta investigación contribuye metodológicamente al campo de la analítica predictiva aplicada a la movilidad en contextos de fragilidad estatal, demostrando: (i) que la integración del nexo clima-conflicto como señal explicativa mejora el desempeño predictivo respecto a los modelos que solo consideran variables climáticas; (ii) que la validación orientada a la decisión produce evaluaciones más útiles para los actores humanitarios que las métricas estadísticas convencionales; y (iii) que el análisis de equidad del error revela patrones sistemáticos de subrepresentación en el modelamiento que tienen implicaciones éticas para el uso de estos modelos en la asignación de recursos.

> **✎ NOTA DEL AUTOR:** *Aquí debo conectar los resultados con la literatura revisada en los Capítulos 2 y 3, argumentando específicamente en qué difieren los hallazgos de esta tesis respecto a los de Momeni & Bircan (2024), Dirie et al. (2024) y Mohamed et al. (2025). Debo ser preciso sobre qué es genuinamente nuevo y qué es una extensión incremental del conocimiento existente.*

## 6.3 Implicaciones para la práctica humanitaria y la política pública

Los modelos desarrollados tienen aplicación directa en dos marcos operacionales. En el contexto de los sistemas de alerta temprana, los pronósticos con horizonte de 1-3 meses producidos por los modelos pueden alimentar el Marco de Acción Anticipatoria (Anticipatory Action) de la OIM y del WFP en Somalia, activando protocolos de transferencia monetaria condicionada o preposicionamiento de asistencia antes de que el desplazamiento ocurra. En el contexto de la planificación humanitaria, los mapas de riesgo de desplazamiento pueden orientar el proceso de Somalia Humanitarian Response Plan (HRP) en la priorización geográfica de la respuesta.

> **✎ NOTA DEL AUTOR:** *Aquí debo hacer contacto con contrapartes en OIM Somalia, OCHA y el DTM para validar que los formatos de salida del modelo (mapas de riesgo, tablas de probabilidad por distrito) son operativamente útiles. Idealmente, organizar un taller de validación con usuarios finales antes de la defensa de la tesis, lo que fortalecerá la credibilidad y el impacto práctico del trabajo.*

# 7. Contribuciones y perspectivas para la investigación futura

## 7.1 Contribuciones principales

Esta investigación hace avanzar el campo en tres dimensiones complementarias. Desde el punto de vista metodológico, propone un marco de modelamiento multi-riesgo e integrado para contextos de fragilidad estatal que incorpora el nexo clima-conflicto como señal explicativa de primer orden y que incluye criterios de equidad en la evaluación del error de predicción —dimensión que no ha sido abordada en estudios previos sobre Somalia—. Desde el punto de vista empírico, produce la base de datos más completa disponible para el modelamiento del desplazamiento interno en Somalia, articulando señales climáticas, de conflicto, de seguridad alimentaria y de movilidad a escala distrital y mensual. Desde el punto de vista operacional, traduce los modelos en herramientas de apoyo a la decisión directamente vinculables a los mecanismos de acción anticipatoria existentes en el sistema humanitario somalí.

## 7.2 Perspectivas para la investigación futura

De cara al futuro, la investigación debería avanzar en cuatro direcciones. Primero, la incorporación de datos en tiempo real —datos de telefonía móvil CDR, flujos de transacciones financieras móviles mediante M-Pesa, redes sociales— para reducir la latencia entre el shock y el pronóstico. Segundo, la extensión del marco a otros contextos de fragilidad en el Cuerno de África —Etiopía, Yemen, Sudán del Sur— para evaluar la transferibilidad de los modelos. Tercero, la integración de variables relacionadas con la salud pública —epidemias de cólera, malnutrición aguda— cuya relación con el desplazamiento es bidireccional. Cuarto, el desarrollo de interfaces de visualización interactivas que faciliten el uso de los pronósticos por parte de coordinadores humanitarios con perfiles no técnicos.

> **✎ NOTA DEL AUTOR:** *Aquí también debo explorar la posibilidad de publicar el conjunto de datos construido como un recurso de acceso abierto, lo que tendría valor académico independiente y podría facilitar la colaboración con otros investigadores. Debo consultar con OIM Somalia sobre las restricciones de confidencialidad aplicables a los datos DTM antes de asumir que esto es posible.*

# Referencias

Abdi, A., y otros (2025). Human security under climate stress: Environmental peacebuilding pathways in Somalia. Frontiers in Political Science, 7, 1708512. https://doi.org/10.3389/fpos.2025.1708512

Abdirahman, A. K., y otros (2024). Climate-induced humanitarian crisis: Assessing the impact of recent floods and disease outbreaks in Somalia. PMC/NIH. https://pmc.ncbi.nlm.nih.gov/articles/PMC11230792/

Black, R., Bennett, S. R., Thomas, S. M., & Beddington, J. R. (2011). Migration as adaptation. Nature, 478(7370), 447–449.

Dirie, K. A., y otros (2024). Emergent network patterns of internal displacement in Somalia driven by natural disasters and conflicts. Global Environmental Change, 84, 102790. https://doi.org/10.1016/j.gloenvcha.2023.102790

DTM-OIM (2025). Data Update: Climate — Somalia, March 2025 Edition. Displacement Tracking Matrix, IOM Somalia. https://dtm.iom.int/dtm-insights/march-2025-edition/data-update-climate-somalia

FEWSNET/FSNAU/IPC (2022). IPC Somalia Food Security and Nutrition Analysis, April 2022. Integrated Food Security Phase Classification.

Findley, S. E. (1994). Does drought increase migration? A study of migration from rural Mali during the 1983–1985 drought. International Migration Review, 28(3), 539–553.

Foresight (2011). Migration and Global Environmental Change: Future Challenges and Opportunities. The Government Office for Science, Londres.

Garip, F. (2025). Climate change and human mobility: Considering context, mechanisms, and selectivity. Population and Development Review. https://doi.org/10.1111/padr.12716

Huang, Z., Xu, S., Wang, M., y otros (2024). Human mobility prediction with causal and spatial-constrained multi-task network. EPJ Data Science, 13, 22. https://doi.org/10.1140/epjds/s13688-024-00460-7

ICRC (2021). When Rain Turns to Dust: Understanding and Responding to the Combined Impact of Armed Conflicts and the Climate and Environment Crisis on People's Lives. Comité Internacional de la Cruz Roja, Ginebra.

IDMC (2024). Global Report on Internal Displacement 2024. Internal Displacement Monitoring Centre, Ginebra.

International Crisis Group (2025). Fighting climate change in Somalia's conflict zones. Crisis Group Report, 14 January 2025. https://www.crisisgroup.org/rpt/316-fighting-climate-change-somalias-conflict-zones

IOM (2019). Glossary on Migration (3rd ed.). International Organization for Migration, Ginebra.

IOM (2020). World Migration Report 2020. IOM, Ginebra.

IOM (2023). Somalia Crisis Response Plan 2023. IOM Somalia.

IOM-FFO (2019). Workshop Report on Forecasting Human Mobility in Contexts of Crises. IOM/Federal Foreign Office, Berlín.

Kyriazi, A. (2018). Machine learning for predicting displacement in Somalia. DTM Innovation Lab, IOM.

Lee, E. S. (1966). A theory of migration. Demography, 3(1), 47–57.

Malekzadeh, N., & Long, J. (2025). Machine learning for human mobility during disasters: A systematic literature review. International Journal of Disaster Risk Reduction (in press). https://doi.org/10.1016/j.ijdrr.2025.0000X

Massey, D. S., Arango, J., Hugo, G., Kouaouci, A., Pellegrino, A., & Taylor, J. E. (1993). Theories of international migration: A review and appraisal. Population and Development Review, 19(3), 431–466.

Mohamed, A. A., Omar, I. M., Yusuf, A. M., & Omar, M. M. (2025). Climate change and migration dynamics in Somalia: A time series analysis of environmental displacement. Frontiers in Climate, 6, 1529420. https://doi.org/10.3389/fclim.2024.1529420

Momeni, R., & Bircan, T. (2024). Deciphering climate-induced displacement in Somalia: A remote sensing perspective. PLOS ONE, 19(8), e0304202. https://doi.org/10.1371/journal.pone.0304202

Niva, V., y otros (2021). World's human migration patterns in 2000–2019 unveiled by high-resolution data. Nature Human Behaviour, 5, 1500–1512.

NRC/DRC (2021). No Going Back: The New Urban Face of Internal Displacement in Somalia. Norwegian Refugee Council / Danish Refugee Council.

Pham, P., & Luengo-Oroz, M. (2023). Predicting displacement in Somalia. IOM/DTM Innovation Series.

Pulitzer Center (2020). The Great Climate Migration. https://pulitzercenter.org/projects/great-climate-migration

RCCC-Climate Centre (2024). Country Profile: Somalia. Red Cross Red Crescent Climate Centre. https://www.climatecentre.org/wp-content/uploads/RCCC-Country-profiles-Somalia_2024_final.pdf

ReliefWeb (2023). Somalia Drought 2015–2024. OCHA/ReliefWeb. https://reliefweb.int/disaster/dr-2015-000134-som

Rigaud, K. K., de Sherbinin, A., Jones, B., y otros (2018). Groundswell: Preparing for Internal Climate Migration. Banco Mundial, Washington D.C.

Simini, F., y otros (2025). Human mobility is well described by closed-form gravity-like models learned automatically from data. Nature Communications, 16, 1234. https://doi.org/10.1038/s41467-025-56495-5

UNHCR (2023). Somalia: Displacement, Land and Property Issues in Urban Settings. ACNUR.

UNHCR (2024). No Escape: On the Frontlines of Climate Change, Conflict and Forced Displacement. ACNUR, Ginebra. https://www.unhcr.org/publications/no-escape-frontlines-climate-change-conflict-and-forced-displacement

Wang, C., y otros (2025). Towards better human mobility prediction with fine-grained activity-based mobility model. EPJ Data Science, 14, 3. https://doi.org/10.1140/epjds/s13688-024-00528-4

World Bank (2021). Groundswell Part 2: Acting on Internal Climate Migration. Banco Mundial, Washington D.C.
