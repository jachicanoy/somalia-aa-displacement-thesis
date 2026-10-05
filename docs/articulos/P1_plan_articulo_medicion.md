# P1 — Plan de artículo: medición del desplazamiento interno en Somalia con instrumentos distintos

**Autor:** Jerson A. Achicanoy (autor único) · **Fecha:** 2026-10-05 · **Estado:** plan (no es texto del artículo)

## 0. Alineación con la tesis (comprobación)

| Criterio | Encaje |
|---|---|
| Objetivo de tesis | **O1** (integración de datos y documentación del proceso de observación) y **brecha (ii)** (proceso de observación del desplazamiento). Base del capítulo 4 de la monografía. |
| Requisito de depósito | Artículo **JCR (SCI/SSCI)** del DAD (0/300 h). |
| Naturaleza | **Descriptivo y de medición.** No contrasta hipótesis predictivas ni afirma efectos causales. Los análisis se fijan en este plan antes de calcularlos (§4); lo calculado ya en la auditoría se declara (§4.6). |
| Dependencias | No depende del visto bueno del ADR-0001 ni de los datos de FSNAU/SWALIM. Licencia: dato público de ACNUR, tratado como CC BY con atribución (igual que HDX); consulta enviada a ACNUR el 2026-10-05 como evidencia (§7). |

## 1. Título provisional

- EN: *Two lenses on the same crisis: comparing humanitarian instruments for measuring internal displacement in
  Somalia and implications for predictive modelling*
- ES: *Dos instrumentos, una crisis: comparación de la medición del desplazamiento interno en Somalia y sus
  implicaciones para el modelado predictivo*

## 2. Preguntas de investigación

1. **RQ1 (concepto y diseño).** ¿Qué representa cada instrumento? Se compara UNHCR PRMN/PSMN con IOM DTM (ETT
   nacional y regional, Baseline 2, Mobility Tracking) en concepto medido (flujo frente a stock), unidad, cobertura
   y su selección, registro de ceros, atribución de causa y origen, y revisiones.
2. **RQ2 (concordancia).** Donde se solapan (llegadas por distrito y mes), ¿cuánto coinciden en magnitud,
   tendencia, picos y momento? ¿Varía la concordancia por distrito, motivo y periodo?
3. **RQ3 (consecuencias).** ¿Cómo afectan los cambios de cobertura y las decisiones de diseño a la serie observada?
   ¿Qué implica para construir variables respuesta, validar modelos y evitar información futura en sistemas de
   alerta temprana y acción anticipatoria?

## 3. Contribución y novedad (estado según búsqueda no sistemática del 2026-10-05)

- **No se encontró** una comparación cuantitativa publicada entre PRMN y DTM para Somalia.
  - [Ouchtar et al. (2025, *PLOS Global Public Health*)](https://doi.org/10.1371/journal.pgph.0005215) usan
    PRMN y DTM para reconstruir la población por distrito. No comparan numéricamente los instrumentos, aunque
    señalan sesgos (p. ej., captura incierta de retornos en el PRMN).
  - [Thalheimer & Oh (2023, *Climate Risk Management* 40:100509)](https://doi.org/10.1016/j.crm.2023.100509)
    proponen un inventario cualitativo de calidad de datos de desplazamiento. Califican el PRMN de Somalia como
    de calidad "alta" sin validarlo contra otra fuente. **Marco directamente reutilizable** para RQ1.
  - Los trabajos predictivos sobre Somalia usan series de desplazamiento sin analizar su medición: Project Jetson
    (ACNUR / UN Global Pulse, llegadas mensuales por región, horizonte de 1–3 meses) y el marco computacional de
    *Journal of Ethnic and Migration Studies* (arXiv:2201.08006). El modelo Foresight del DRC trabaja a escala
    país y a 1–3 años; según la revisión de Centre for Humanitarian Data (2020), "is not able to capture dynamic
    or sudden-onset displacement situations".
- **Aporte propuesto:**
  - primera comparación cuantitativa entre instrumentos para Somalia;
  - un marco que conecta las características de medición con decisiones de modelado (definición de etiquetas,
    validación, uso de información no disponible al predecir);
  - evidencia de revisiones retrospectivas en la propia serie de desplazamiento.
- **Búsqueda en OpenAlex (2026-10-05).** Script `scripts/analysis/p1_literature_openalex.py`, 5 cadenas,
  2.021 registros únicos (registro en `outputs/p1/literature/`). Cribado por título y resumen: 324 registros
  sobre desplazamiento en Somalia; 15 relevantes en `screened_relevant.csv`. **Ninguno compara cuantitativamente
  PRMN y DTM.** Los más cercanos:
  - Thalheimer & Oh (2023): inventario cualitativo (ya citado arriba).
  - *Annals of Applied Statistics* (2025, doi:10.1214/24-aoas1959): panel bayesiano semanal 2017–2023 que modela
    "imperfect data" y compara con benchmarks. No compara instrumentos. **Leer completo.**
  - *Conflict and Health* (2026, doi:10.1186/s13031-026-00837-7): nuevos IDP distrito-mes 2016–2023 con CDI,
    IPC y precio del agua. Relevante para la tesis; verificar la fuente del outcome.
  - arXiv:2506.22120 (2025) dice usar la "displacement tracking matrix" de Somalia con 20.220 movimientos;
    **verificar** si es en realidad PRMN. Si lo es, ilustra la confusión de instrumentos que motiva RQ1.
- **Limitaciones de la búsqueda:** OpenAlex no equivale a Scopus/WoS; cribado solo por título y resumen; no
  cubre literatura gris (informes de OIM, ACNUR, IDMC). En particular, **IDMC podría triangular PRMN y DTM** en sus
  estimaciones para Somalia: revisar su metodología (GRID) antes de afirmar novedad. [VERIFICAR]
- **Pendiente:** repetir la búsqueda en Scopus/WoS y revisar la metodología de IDMC antes del envío.

## 4. Datos y métodos (definidos antes del análisis)

**Datos:**
- UNHCR PRMN/PSMN: exportación Power BI, ene-2016 → ago-2026; versión de HDX hasta ago-2023.
- IOM DTM:
  - ETT nacional (oct-2023 → sep-2026);
  - ETT Bay y Gedo (2022–23);
  - Baseline 2 R1–R3;
  - Mobility Tracking 2016–17.
- Todo está auditado en `docs/07_AUDITORIA_DATOS_RAW_TECNICO.md`.

**4.1 Caracterización de instrumentos (RQ1).** Tabla comparativa basada en la documentación de los productores y
en el inventario de Thalheimer & Oh (2023), adaptado. Dimensiones: concepto, unidad, método (informantes clave,
hogares), selección de cobertura, ceros, origen y causa, frecuencia, latencia, revisiones y licencia.

**4.2 Huella de monitoreo en el tiempo (RQ3).**
- Distritos y asentamientos con registro por mes, para cada instrumento.
- Cambios de régimen documentados por el productor: reducción de distritos del ETT en 2025; huella del PRMN en
  2016–17 y desde 2024.

**4.3 Concordancia en el solapamiento (RQ2).** Unidad: distrito de llegada × mes, con nombres armonizados. Se
usan solo celdas con registro en ambos instrumentos, con análisis de sensibilidad sobre la regla de ceros.
- **Magnitud:** Spearman, concordancia de Lin en escala log1p y Bland–Altman sobre el log-cociente (sesgo y
  límites de concordancia).
- **Picos:** coincidencia de meses en el decil superior de cada distrito (kappa de Cohen).
- **Momento:** correlación cruzada con desfase −2 … +2 meses.
- **Heterogeneidad:** por distrito, por motivo (sequía, inundación, conflicto) y por periodo (ETT Bay 2022–23
  frente a ETT nacional 2023–26).

**4.4 Revisiones (RQ3).** Versión HDX (descarga 2026-10-03) frente a exportación PSMN (2026-10-03), por año, motivo
y distrito.

**4.5 Implicación para el modelado (RQ3), demostración sin modelos predictivos.** Se define una etiqueta
operacional ("mes de pico" por distrito) con cada instrumento y se mide cuántas etiquetas coinciden. Ilustra que
la elección del instrumento cambia el objetivo que aprendería un modelo.

**4.6 Declaración.** Durante la auditoría ya se calcularon algunos resultados exploratorios: Spearman 0,12
(ETT nacional, 269 distrito-mes) y 0,24 (ETT Bay, 31), y la cobertura y las revisiones. Se reportarán como tales y
se recalcularán con el protocolo de §4.3.

**Resultados con el protocolo (2026-10-05; `scripts/analysis/p1_build_panels.py` y `p1_concordance.py`).**

| Comparación | Celdas | n | Spearman | CCC de Lin (log1p) | Sesgo BA (log) | LoA BA | Cociente totales PRMN/DTM |
|---|---|---|---|---|---|---|---|
| ETT nacional, principal | intersección (34 distritos, 31 meses) | 313 | 0,23 | 0,17 | −1,29 | [−5,07; 2,49] | 1,48 |
| ETT nacional, sensibilidad | unión con ceros | 991 | −0,00 | — | — | — | — |
| ETT Bay, principal | intersección | 32 | 0,31 | — | — | — | 2,16 |

- Picos (15 distritos): kappa 0,20 (decil) y 0,19 (cuartil).
- Desfase: correlación mediana ≈ 0 en −2…+2 meses.
- Por distrito: rho de −0,20 (Doolow) a 0,63 (Luuq).
- Por motivo: conflicto 0,21, sequía 0,29, inundación 0,15, otros 0,05.
- Bland–Altman muestra sesgo proporcional.

**Cambio declarado:** el 0,12 exploratorio pasa a 0,23 por la tabla de equivalencias de nombres y la agregación de
los subdistritos de Banadir (269 → 313 celdas). Debe declararse en el manuscrito. Los IC bootstrap por distrito no
estaban en §4.3: si se añaden, se presentan como análisis adicional.

## 5. Figuras y tablas previstas

1. Tabla de caracterización de instrumentos (RQ1).
2. Línea de tiempo de cobertura de cada instrumento, con número de distritos por mes.
3. Mapa de distritos con solapamiento entre instrumentos.
4. Diagrama de Bland–Altman y gráfico de dispersión log-log por periodo.
5. Concordancia por distrito (gráfico de puntos ordenado) y por motivo.
6. Revisiones HDX frente a PSMN por año y motivo.

## 6. Limitaciones previstas

- Solapamiento solo en el lado de **llegada** y en distritos priorizados por el ETT, por lo que la concordancia no
  es generalizable al resto del país.
- Ninguna de las dos fuentes es la "verdad": se mide **concordancia**, no exactitud.
- La armonización de nombres de distrito y de calendarios (semana ETT frente a semana y mes PRMN) puede introducir
  errores; se documenta en el código.

## 7. Requisitos y riesgos

- [x] **Licencia de la exportación PRMN/PSMN.** Dato público de ACNUR; se usa con atribución bajo los mismos términos
      que la versión HDX (CC BY). Consulta enviada a ACNUR Somalia el 2026-10-05 (metodología PRMN→PSMN, cobertura
      2024–25, diccionario); se guarda como evidencia. Si la respuesta aporta metodología, se incorpora a RQ1.
- [ ] **Términos de uso de los datos DTM** para publicar (HDX/DTM).
- [ ] **Conflicto de intereses y afiliación.** Declarar el puesto en FAO; el artículo no usa datos internos de FAO.
- [ ] Revisar la **política editorial** de la revista elegida (datos, código, declaraciones de autoría y de
      herramientas).

## 8. Revistas candidatas (**indexación JCR y cuartil por verificar** antes de elegir)

| Revista | Por qué encaja |
|---|---|
| *Climate Risk Management* | Publicó el inventario de Thalheimer & Oh (2023), antecedente directo. |
| *Disasters* | Medición humanitaria y datos de desastres. |
| *Population, Space and Place* | Medición de movilidad y migración. |
| *International Journal of Disaster Risk Reduction* | Ya figuraba en el plan; alcance amplio en riesgo de desastres. |
| *Journal of Ethnic and Migration Studies* | Publicó el marco de predicción de desplazamiento ligado a Jetson. |

## 9. Siguiente paso propuesto (pendiente de confirmación)

1. Búsqueda sistemática en Scopus/WoS con cadenas del tipo ("internal displacement" OR IDP) AND (data OR
   measurement OR "data quality") AND (comparison OR discrepanc* OR concordance) AND (Somalia OR "Horn of Africa"),
   más una variante sin restricción geográfica.
2. Script `scripts/analysis/p1_concordance.py` con el protocolo de §4.3–4.5.

## Fuentes consultadas (2026-10-05)

- Ouchtar Y, Ali DA, Ahmed YA, Checchi F (2025). Reconstructing Somalia's population: A district level analysis. *PLOS Glob Public Health* 5(9): e0005215. https://doi.org/10.1371/journal.pgph.0005215
- Thalheimer L, Oh WS (2023). An inventory tool to assess displacement data in the context of weather and climate-related events. *Climate Risk Management* 40: 100509. https://doi.org/10.1016/j.crm.2023.100509
- UN Global Pulse — Using AI to model displacement in Somalia (Project Jetson): https://www.unglobalpulse.org/project/using-artificial-intelligence-to-model-displacement-in-somalia/
- Predictive modelling of movements of refugees and IDPs: towards a computational framework, *JEMS* 49(2). https://doi.org/10.1080/1369183X.2022.2100546 (preprint arXiv:2201.08006)
- Centre for Humanitarian Data (2020). Reviewing the Danish Refugee Council's Foresight Model: https://centre.humdata.org/reviewing-the-danish-refugee-councils-foresight-model/
- Blair, C. W. Dynamics of internal displacement and conflict in Somalia, *JEMS* 52(4), 2025 (no leído: acceso bloqueado; https://doi.org/10.1080/1369183X.2025.2595818)
- Overlapping disaster and conflict events reveal gaps in displacement reporting in the Philippines, *J Int Humanit Action* (2026) (no leído: límite de acceso; https://link.springer.com/article/10.1186/s41018-026-00209-z)
