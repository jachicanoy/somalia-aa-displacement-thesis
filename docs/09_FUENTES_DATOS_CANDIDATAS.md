# 09 — Fuentes de datos candidatas (antes del ADR-0001)

**Fecha:** 2026-10-03 · **Estado:** exploración documental. El PRMN (HDX) se descargó y auditó el 2026-10-03 (Paso 09 de `07_…TECNICO.md`).

Columna "Verificado": **sí** = comprobado hoy en la página del productor o en un repositorio oficial;
**no** = conocido pero pendiente de comprobar (cobertura, vigencia, licencia).

## 1. Variable respuesta (desplazamiento)

| Fuente | Qué mide | Cobertura conocida | Acceso / licencia | Verificado | Notas para la tesis |
|---|---|---|---|---|---|
| **UNHCR PRMN** (Protection & Return Monitoring Network) — dataset HDX "Somalia: Internally Displaced Persons (IDPs)" | Desplazamientos (flujos) reportados por mes; en los dashboards, por región/distrito de origen y llegada y por motivo (sequía, inundación, conflicto, otros) | HDX: **ene-2016 → ago-2023**, mensual, última actualización 16-oct-2023 | XLSX/CSV en HDX, licencia **CC BY** | sí: **descargado y auditado** | 62.471 filas semana × origen × destino × motivo × necesidad; 92 meses sin huecos; 78 distritos de llegada; huella estable desde 2018; sin ceros; no concatenable con el ETT (Spearman 0,24 frente a ETT Bay). |
| UNHCR PRMN — dashboards mensuales 2024–2025 | Mismo instrumento, publicado como PDF por región/distrito | Dashboards hasta **nov-2025**; informe anual 2025 publicado el 3-may-2026 (título "PSMN") | PDF en ecoi.net / UNHCR Operational Data Portal | sí | Datos posteriores a ago-2023 en formato tabular: no confirmado. Aclarar con UNHCR Somalia si existe extracción tabular y qué cambió con "PSMN". |
| IOM DTM — ETT nacional (ya en disco) | Llegadas semanales a asentamientos priorizados | oct-2023 → sep-2026, con huecos | HDX / DTM | sí (auditoría) | Ver `07_…TECNICO.md`. |
| IDMC — GIDD (eventos y totales por país; API) | Desplazamientos por desastre y conflicto, a nivel de evento o país-año | Global, anual / por evento | API IDMC; dataset "idmc event data for som" en HDX | parcial (existe) | Útil como referencia agregada, no para panel subnacional. |
| CCCM Cluster — New Arrivals Tracker (NAT) | Llegadas a sitios gestionados por socios CCCM | 2022 → ? | ? | no | Herramienta distinta del ETT (el productor lo advierte). Solo como validación cruzada. |

**Limitaciones del PRMN documentadas por su evaluación (NRC, 2021):**
- recolección por entrevistas presenciales o telefónicas con población afectada o informantes clave, en
  puntos de llegada, asentamientos IDP y centros de tránsito;
- una sola causa por registro, de entre 18 opciones;
- problemas de idioma de los monitores;
- retrasos de uno a dos meses en el análisis;
- la red excluye por diseño los movimientos transfronterizos.

Implicaciones: el PRMN también es un proceso de observación con sesgos (red de monitores, acceso), y la
latencia de 1–2 meses limita los rezagos utilizables.

**Antecedente directo:** UNHCR Innovation, *Project Jetson* (2017). Experimento de predicción de
movimientos de desplazados en Somalia con aprendizaje automático, usando precios, lluvia y conflicto. La
página del Migration Data Portal no especifica las fuentes ni da métricas de desempeño. Es imprescindible
revisarlo en el estado del arte y como posible baseline. Revisar también arXiv:2201.08006 (marco
computacional de predicción de movimientos de refugiados e IDP).

## 2. Predictores

| Familia | Fuente | Por qué | Verificado | Riesgo de leakage o comparabilidad |
|---|---|---|---|---|
| Precipitación | CHIRPS (crudo, diario/pentadal/mensual) | Anomalías, SPI, extremos a distrito | no (conocida) | Versión preliminar vs. final; umbrales solo con datos de entrenamiento |
| Clima reanálisis | ERA5 / ERA5-Land | Temperatura, humedad del suelo | no | Latencia de unos días |
| Vegetación | MODIS/eMODIS NDVI; FAO ASI | Estrés agropastoral | no | Productos compuestos con desfase |
| Ríos (inundación) | FAO SWALIM: niveles de los ríos Juba y Shabelle, estado de roturas de ribera | Señal directa de inundaciones ribereñas | parcial (existen productos en SODMA/OKFN) | Continuidad de las estaciones |
| Descarga fluvial pronosticada | GloFAS | Pronóstico disponible en el origen de predicción (clave para AA) | no | Usar el pronóstico archivado, no el reanálisis |
| Pronóstico estacional | ICPAC / C3S | Información disponible ex ante | no | Igual |
| Conflicto | ACLED (en disco); **UCDP GED / Candidate** | UCDP publica versiones mensuales (Candidate) y anuales: permite reconstruir lo disponible en cada fecha | sí (existe el Candidate Events Dataset) | ACLED: una sola versión → riesgo de leakage |
| Seguridad alimentaria | IPC (API), FSNAU; FEWS NET | Vulnerabilidad acumulada | no | Clasificación actual vs. proyección; estado actual de FEWS NET por confirmar |
| Precios | FSNAU / WFP VAM (HDX) | Precios de alimentos y ganado (catalizadores en Jetson) | no | Latencia de publicación |
| Población | WorldPop, GHSL, OCHA COD-PS | Exposición y denominadores | no | Estimaciones modelizadas |
| Límites | OCHA COD-AB Somalia (HDX) | Unión espacial y agregación de ráster | no | Distritos nuevos frente a los 74 "oficiales" |
| Acceso | DTM B2 (en disco: motivos de inaccesibilidad), mapas de acceso OCHA | Proceso de observación y equidad | parcial | — |

## 3. Qué decidir con esto

Opciones para el ADR-0001 (resumen):
- **A.** ETT nacional: reciente, semanal, pocos distritos, solo destino.
- **C.** PRMN 2016–ago-2023 en HDX: serie larga mensual de flujos con causa y origen-destino; validar
  esquema y cobertura.
- **A + C** como dos estudios separados (sin concatenar), útil para medir la transferibilidad entre
  instrumentos.

Antes de decidir:
1. ~~Descargar y auditar el PRMN~~ (hecho: Paso 09).
2. Preguntar a UNHCR Somalia por los datos tabulares posteriores a ago-2023 y por el cambio a "PSMN".
3. Confirmar la licencia del uso académico.

## Fuentes consultadas (2026-10-03)
- HDX — Somalia: Internally Displaced Persons (IDPs): https://data.humdata.org/m/dataset/somalia-internally-displaced-persons-idps
- UNHCR Operational Data Portal — Somalia: Internal Displacement: https://data.unhcr.org/en/dataviz/1
- NRC (2021) Evaluation of the PRMN: https://www.nrc.no/globalassets/pdf/evaluations/evaluation-of-the-prmn/prmn-evaluation-report---21092021.pdf
- UNHCR Somalia PRMN dashboard nov-2025 (ecoi.net): https://www.ecoi.net/en/file/local/2135143/UNHCR%20Somalia%20PSMN%20Displacement%20and%20Protection%20Information%20-%20Region%20Level%20Dashboard%20-%20Nov%202025.pdf
- UNHCR Somalia PSMN Annual Report 2025: https://data.unhcr.org/es/documents/details/122295
- Migration Data Portal — Project Jetson: https://migrationdataportal.org/data-innovation/Project-Jetson-experiment-predicting-movements-displaced-Somalia-machine-learning
- arXiv:2201.08006: https://arxiv.org/pdf/2201.08006
- IDMC GIDD / API: https://internal-displacement.org/database/api-documentation ; HDX: https://data.humdata.org/dataset/idmc-event-data-for-som
- UCDP downloads (Candidate Events Dataset): https://ucdp.uu.se/downloads/
- SWALIM / SODMA (estado de roturas de ribera Juba y Shabelle): https://sodma-dev.okfn.org/dataset/status-of-river-breakages-along-juba-and-shabelle-rivers-issued-february-20221

## Revisión del UNHCR Data Portal — Somalia (situación Horn of Africa), 2026-10-03

URL: https://data.unhcr.org/en/situations/horn/location/192

- **Population Dashboards** (mensuales; el último es del 31-ago-2026, doc. 124245). Contienen **stocks**:
  3,3 M de IDP en Somalia ("includes seasonally displaced individuals due to natural disasters"; fuentes:
  Governments, UNHCR, IOM), además de refugiados y retornados. No incluyen flujos por distrito ni por mes,
  así que **no sirven como variable respuesta**. Como mucho, como contexto o denominador nacional.
- **"UNHCR Somalia PRMN Internal Displacements"** (doc. 100665, abril de 2023): informe mensual en PDF con
  totales por motivo y por región de salida y llegada. Es el mismo contenido que el XLSX de HDX, en
  formato agregado, así que no aporta datos nuevos.
- **Visualización "Somalia: Internal Displacement"** (dataviz/1, publicada en 2017): enlaza al tablero
  dc.js de GitHub (`unhcr/dataviz-somalia-prmn`). Sin descarga tabular en el portal; queda pendiente
  revisar si el repositorio contiene los datos.
- El portal **no ofrece datos tabulares del PRMN posteriores a ago-2023**. Sigue siendo necesaria la
  consulta a UNHCR Somalia.

## UNHCR Microdata Library (NADA), 2026-10-03

- La web filtra con `country[]=198`; la **API pública** (NADA) usa
  `https://microdata.unhcr.org/index.php/api/catalog/search?country=SOM&ps=300`. Ficha de cada estudio:
  `.../api/catalog/{idno}`; variables: `.../api/catalog/{idno}/variables`. Consulta reproducible:
  `scripts/exploration/10_unhcr_microdata_catalog.py` → `outputs/exploration/10_unhcr_microdata_somalia.csv`.
- Somalia: **16 estudios, ninguno del PRMN** ni de flujos de desplazamiento. Son encuestas transversales:
  - Livelihoods Programme Monitoring Beneficiary Survey (2017–2024; acceso *licensed*, solo beneficiarios
    de programas: no es representativa);
  - World Bank Somali High Frequency Survey (2016, 2017 W2) y COVID-19 HFPS (2020–21);
  - REACH: Detailed Site Assessment de 2021 (sitios IDP), JMCNA 2019, evaluaciones de asentamientos de
    Baidoa (2017) y Kismayo (2016);
  - JIPS: perfil de IDP en Hargeisa (2015).
- Utilidad para la tesis: **no sirve como variable respuesta**. Algunas encuestas (SHFS, JMCNA, DSA)
  podrían dar covariables de vulnerabilidad o de condiciones de sitio, pero son puntuales, con muestreos
  distintos y sin serie temporal. Las de acceso *remote* remiten a otros repositorios (HDX, Banco Mundial).

## Actualización: PRMN → PSMN, datos hasta ago-2026 (2026-10-03)

- El tablero Power BI de UNHCR Somalia aparece en el portal como **"Protection and Solutions Monitoring
  Network (PSMN) Somalia"** (https://data.unhcr.org/fr/dataviz/440, publicado el 8-dic-2025; socios: NRC y
  ACNUR). Su exportación (hoja `GitHub_XLSX_Dataset_PRMN_202609`) cubre **ene-2016 → ago-2026** y queda
  como **fuente principal candidata**, por delante de la versión de HDX (Paso 11 de `07_…TECNICO.md`).
- La nota de metodología (doc. 53888) sigue siendo la de feb-2017; no hay una nota pública para el PSMN.
  **Pendiente:** pedir a UNHCR Somalia o a NRC la fecha del cambio PRMN → PSMN, los cambios de método o de
  red de socios, los motivos de la menor cobertura en 2024–2025 y la licencia de uso de la exportación.
