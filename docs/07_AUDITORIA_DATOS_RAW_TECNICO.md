# 07 — Auditoría técnica de `data/raw` (Paso 0)

**Fecha:** 2026-10-03 · **Estado:** exploratorio (no confirmatorio) · **Autor:** J. A. Achicanoy (con asistencia de Claude)

> Este documento registra, paso a paso, la primera auditoría de los datos crudos tras el reinicio del
> proyecto (octubre de 2026). No se reutiliza ningún análisis previo. Todo lo que aquí se afirma procede
> de los scripts de `scripts/exploration/` y de sus salidas en `outputs/exploration/`. Ninguna cifra de
> este documento es un resultado de la tesis: son **diagnósticos de los datos** para tomar decisiones de
> diseño (ADR) antes de modelar.

---

## 0. Preparación del entorno de trabajo

| Acción | Motivo |
|---|---|
| Se movieron a `legacy/data_raw_pre_2026-10/` (sin borrar nada) los scripts `.py`, `Codigos/`, `Findings/`, `Reporte de Datos/`, `DTM_2017_Merged.csv` y un archivo de bloqueo `~$` que estaban dentro de `data/raw`. | `data/raw` debe contener **solo descargas originales**, de solo lectura. Material derivado o de análisis previo dentro de `raw` contamina el manifiesto SHA-256 y mezcla datos con resultados no validados. |
| `legacy/` se añadió a `.gitignore` (excepto `legacy/README.md`). | Contiene datos derivados; no debe versionarse. |
| Se eliminaron las dos carpetas que quedaron vacías (`data/raw/Codigos`, `data/raw/Reporte de Datos`). | Limpieza. |
| Scripts de exploración en `scripts/exploration/` (código y comentarios en inglés, según `CLAUDE.md`); salidas en `outputs/exploration/`. | Separar la exploración del paquete `src/somdisp` (que será el pipeline confirmatorio). |

Entorno usado: Python 3.10.12, pandas 2.3.3, openpyxl 3.1.5, matplotlib 3.10.9 (máquina local).
**Nota:** el proyecto declara Python ≥ 3.11 (`environment.yml`); los scripts son compatibles con 3.10,
pero conviene alinear el entorno local con `environment.yml`.

Orden de ejecución (desde la raíz del repositorio):

```bash
python scripts/exploration/01_inventory.py
python scripts/exploration/02_dtm_schemas.py
python scripts/exploration/03_ett_national.py
python scripts/exploration/04_other_dtm_instruments.py
python scripts/exploration/05_acled.py
python scripts/exploration/06_chirps.py
python scripts/exploration/07_spatial_keys.py
python scripts/exploration/08_timeline.py      # requiere la salida del paso 03
python scripts/exploration/09_prmn.py
python scripts/exploration/10_unhcr_microdata_catalog.py   # requiere internet
python scripts/exploration/11_prmn_2026.py                # requiere la salida del paso 03
```

`_common.py` centraliza rutas, la clasificación de archivos por **instrumento** (no por año), la
detección de la fila de encabezado y la elección de la hoja principal de cada libro Excel.

---

## Paso 01 — Inventario (`01_inventory.py`)

**Para qué sirve:** saber exactamente qué hay antes de decidir nada; clasificar por instrumento de
recolección, porque instrumentos distintos miden conceptos distintos.

**Salidas:** `01_inventory_files.csv`, `01_inventory_sheets.csv`.

**Resultado:** 75 archivos, 190,1 MB (79 archivos y 193,0 MB tras añadir el PRMN en el Paso 09).

| Instrumento | Archivos | MB | Qué es |
|---|---:|---:|---|
| `DTM_MT_ROUNDS_2016_17` | 15 | 10,2 | Rondas de Mobility Tracking, jun-2016 a nov-2017 |
| `DTM_FMR` | 3 | 1,9 | Flow Monitoring (puntos de tránsito), oct-2017, ene-2018, oct-2018 |
| `DTM_BASELINE_B2` | 4 | 12,1 | Baseline 2: R1 (2020–22, incl. archivo sep-2020), R2 (2023–24), R3 (2024) |
| `DTM_ETT_GEDO` | 1 | 0,3 | ETT piloto, solo región de Gedo, solo sequía |
| `DTM_ETT_BAY` | 15 | 4,8 | ETT sequía, solo región de Bay, mezclado con CCCM NAT |
| `DTM_ETT_NATIONAL` | 5 | 38,7 | ETT multi-amenaza, oct-2023 en adelante |
| `ACLED` | 1 | 121,7 | Extracto de eventos de conflicto (descarga 2026-04-28) |
| `CHIRPS_DERIVED` | 31 | 0,3 | CSV anuales 1995–2025 **ya procesados** (no CHIRPS crudo) |

No hay archivos idénticos (Paso 02 compara SHA-256), pero sí **releases acumulativos que se solapan**
(p. ej. ETT Bay R08 y R09 contienen la hoja "R1 to R9"; ETT nacional w46 y w51 son dos cortes del
mismo levantamiento).

---

## Paso 02 — Esquemas y metodología del productor (`02_dtm_schemas.py`)

**Para qué sirve:** identificar la hoja con los registros, sus columnas reales y, sobre todo, **lo que
el propio DTM dice de su metodología** (hojas README/Methodology copiadas literalmente a
`02_dtm_methodology.txt`). Es la base documental para la regla 4 de `CLAUDE.md` (consistencia de
instrumentos).

**Salidas:** `02_dtm_main_sheets.csv`, `02_dtm_columns.csv`, `02_dtm_methodology.txt`,
`02_duplicate_files.csv`.

**Hallazgos clave (citando la metodología del productor):**

1. **ETT es una herramienta de crisis, con cobertura intencional (no muestral).** "ETT is a crisis-based
   tool that tracks sudden displacement triggered by specific events or emerging crises […] the ETT
   coverage focuses on the main urban centers and surrounding villages […] none of the districts have a
   full coverage." → La variable observada son **llegadas a centros urbanos priorizados**, no el
   desplazamiento de la población del distrito.
2. **"New arrivals" no son nuevos desplazados.** "This number doesn't represent new IDPs as new arrivals
   may be primary but also secondary displacements."
3. **Origen y causa se registran para la mayoría.** "the place of origin assessed for new arrivals in one
   location is the place of origin of the majority of these new arrivals. The detailed information on all
   places of origin is not collected." → No existen flujos origen-destino completos.
4. **La cobertura cambia con la financiación y el acceso.** Feb-2025: 25 distritos; desde jul-2025: 15
   ("due to limited funding"); brecha 2–20 ago-2025; desde ago-2025: 5 distritos. Abr–sep 2024: hasta 22
   distritos; desde la semana 28: 4 distritos ("Results […] cannot be compared to previous rounds").
5. **Cambio de modo de recolección en 2026.** Desde jun-2026, entrevistas **telefónicas** en 5 distritos
   y presenciales en 8 distritos nuevos (Somaliland, Puntland). Cambio de instrumento dentro de la misma
   campaña.
6. **ETT 2022–23 (Bay, Gedo) era solo sequía**; la herramienta se reestructuró a multi-amenaza en
   oct-2023. Bay mezcla ETT (DTM, ubicaciones fijas, stock + flujos) con NAT (CCCM, sitios variables,
   solo flujos, periodo de recuerdo distinto); el productor advierte que no son equivalentes.
7. **Baseline 2 es stock por asentamiento**, levantado de forma escalonada por región (R1 duró de feb-2020
   a ene-2022), con entrevistas telefónicas donde no hay acceso y advertencias de doble conteo.

---

## Paso 03 — ETT nacional en profundidad (`03_ett_national.py`)

**Para qué sirve:** es el único instrumento con **llegadas semanales con causa** en varias regiones; es
el principal candidato a variable respuesta. Hay que comprobar si soporta un panel distrito × tiempo.

**Salidas:** `03_ett_files_summary.csv`, `03_ett_district_week_panel.csv` (exploratorio, **no** es
insumo de modelado), `03_ett_weeks_per_district.csv`, `03_ett_cause_share.csv`,
`03_ett_revisions_w46_vs_w51.csv`, `03_ett_coverage_heatmap.png`.

| Release | Periodo | Registros | Semanas | Distritos | Asentamientos | Llegadas |
|---|---|---:|---:|---:|---:|---:|
| sinceOct2023_2024_w8 | 2023-10-07 → 2024-02-21 | 11.217 | 21 | 45 | 2.520 | 271.073 |
| sinceApr2024_R40 | 2024-03-30 → 2024-12-31 | 17.167 | 41 | 22 | 2.943 | 237.958 |
| sinceFeb2025_w46 | 2025-02-08 → 2026-01-14 | 34.648 | 48 | 25 | 3.818 | 395.196 |
| sinceFeb2025_w51 | 2025-02-08 → 2026-02-18 | 36.862 | 53 | 25 | 3.855 | 419.917 |
| sinceJune2026_w14 | 2026-06-14 → 2026-09-16 | 7.490 | 15 | 13 | 2.071 | 71.643 |

Respuestas a las preguntas del script:

- **Q1 Estructura.** Una fila = un asentamiento en una fecha de evaluación (en los releases 2023–24 hay
  hasta 2 filas por asentamiento-fecha: 162 duplicados, eliminados en el panel exploratorio). La cantidad
  es `Total new arrivals since last week`; `New arrivals since last week` es un indicador Sí/No.
- **Q2 Esquema.** El release de oct-2023 usa otro esquema (`Location ID` en vez de `Settlement ID`,
  incluye stock de IDP y coordenadas). Deriva del instrumento entre campañas.
- **Q4 Ceros.** El 100 % de las filas tiene llegadas > 0: **los ceros no se registran**. Una celda
  distrito-semana vacía puede significar "no evaluado" o "evaluado sin llegadas", y **no se puede
  distinguir** con los datos a nivel de registro. Las hojas "Data collection week" (nº de asentamientos
  evaluados por semana) pueden ayudar a reconstruir la cobertura; queda pendiente.
- **Q5 Causa.** Una sola causa por registro ("main cause of the majority"). Reparto de llegadas por
  razón (releases más recientes, sin duplicados): inundación 33,6 %, sequía 33,4 %, conflicto 31,2 %,
  desalojo 1,4 %, otros 0,5 %. Son llegadas **atribuidas** por informantes clave, no volúmenes por causa.
- **Q6 Revisiones.** w46 vs w51: los 34.648 registros comunes son idénticos (0 cambios en llegadas o
  causa). No hay evidencia de revisiones retrospectivas *dentro* de una campaña con estos dos cortes.
- **Q3 Cobertura.** 54 distritos alguna vez evaluados; 155 semanas calendario; 130 con algún registro;
  solo el **21,7 %** de las celdas distrito-semana tiene datos; mediana de 14 distritos por semana
  (mín. 2, máx. 39). Distritos con registro casi continuo: Baidoa (113 semanas, 72,9 %), Dayniile y
  Kahda (106, 68,4 %), Doolow (97), Diinsoor (86). El resto está por debajo del 47 %.

![Cobertura ETT](../outputs/exploration/03_ett_coverage_heatmap.png)

---

## Paso 04 — Otros instrumentos DTM (`04_other_dtm_instruments.py`)

**Para qué sirve:** comprobar si algún instrumento anterior puede **encadenarse** con el ETT nacional
para obtener una serie más larga (mismo concepto, misma unidad, cobertura comparable).

**Salidas:** `04_mt_rounds_coverage.csv`, `04_ett_bay_tools.csv`, `04_instrument_summary.csv`.

**A. Rondas MT 2016–17.** Las rondas 1–3 tienen formatos distintos (listas de asentamientos/sitios);
desde la ronda 4 el formato "BA" es por distrito. La cobertura **crece** de 9 distritos (R5, ene-2017) a
61 (R15, nov-2017). El stock nacional pasa de 237.038 a 1.187.838 IDP (×5,0), pero en los 9 distritos
presentes en todas las rondas de 2017 pasa de 237.038 a 584.941 (×2,5): **el 63 % del aumento nacional
corresponde a distritos que se fueron incorporando**, donde no se puede separar desplazamiento real de
expansión de cobertura. Las columnas de causa (`Conflict`, `Natural Disaster`, …) son **indicadores
binarios por distrito**, no volúmenes. Concepto: stock acumulado, no llegadas.

**B. ETT Bay.** Dos herramientas en la misma hoja: ETT (32 rondas, 2022-09-17 → 2023-05-17, 4.573
registros) y NAT (31 rondas, 2022-10-06 → 2023-05-18, 1.407 registros), 5 distritos, solo sequía.
*Corrección del 2026-10-03:* la primera versión de esta auditoría daba como fecha final el 2023-08-02. El
campo de fecha mezcla fechas de Excel, texto ISO, texto `dd-Mon-yy` y una fila de etiquetas HXL
(`#date+occurred`). Ahora se interpreta con `_common.parse_mixed_dates`; con ello, cada ronda queda en una
ventana de ≤ 6 días y ninguna fecha se aleja más de 10 días de la mediana de su ronda. Falta la ronda 16.

**C. Baseline 2.**

| Release | Asentamientos | Distritos | Fechas | Accesibilidad declarada | Entrevista telefónica |
|---|---:|---:|---|---|---:|
| sep-2020 (MT B2 público) | 2.027 | — | sin campo de fecha | — | — |
| R1 | 9.517 | 78 | feb-2020 → ene-2022 (README, escalonado) | — | — |
| R2 | 10.999 | 81 | 2023-02-06 → 2024-01-10 | 27,9 % inaccesible, 5,3 % parcial | 22,0 % |
| R3 | 12.090 | 82 | 2024-02-14 → 2024-09-19 | 24,4 % inaccesible, 6,4 % parcial | 21,9 % |

R3 incluye motivos de inaccesibilidad, entre ellos "Presence of AS". Es una variable útil para
**modelar el sesgo de observación**, no para el outcome.

**Conclusión del paso:** **ningún** instrumento anterior a oct-2023 mide el mismo concepto que el ETT
nacional con cobertura comparable. Por la regla 4 de `CLAUDE.md`, no se concatenan. B2 sirve como stock
de exposición o denominador, no como outcome.

---

## Paso 05 — ACLED (`05_acled.py`)

**Para qué sirve:** valorar ACLED como predictor de conflicto: cobertura, precisión espacial y temporal y
**latencia de publicación** (riesgo de leakage).

**Salidas:** `05_acled_summary.csv`, `05_acled_som_by_year.csv`, `05_acled_som_latency.csv`.

- Extracto regional: 211.669 eventos de 19 países de África oriental y austral; Somalia: 75.445 eventos,
  2015-01-01 → 2026-04-24, 18 admin1 y 74 admin2 (solo nombres, sin p-codes).
- Precisión geográfica en Somalia: 78,5 % exacta (1), 21,2 % cercana (2), 0,3 % regional (3).
  Precisión temporal: 99,2 % al día.
- Eventos por año: entre 4.566 (2015) y 7.300 (2023); **10.947 en 2025** (+50 % frente a 2023). Antes de
  interpretarlo como escalada hay que descartar un cambio de cobertura o de fuentes de ACLED (pendiente
  de verificar con la documentación de ACLED).
- **Latencia:** `timestamp` es la **última modificación** del registro. Mediana = 1.199 días tras el
  evento; el 88,5 % de los eventos se modificó más de 30 días después. El extracto es **una sola
  vintage**: no permite saber qué información estaba disponible en una fecha de predicción pasada.
  → Hace falta una estrategia explícita (rezagos conservadores o vintages sucesivas) para evitar
  leakage.

---

## Paso 06 — CSV derivados de CHIRPS (`06_chirps.py`)

**Para qué sirve:** decidir si estos CSV pueden reutilizarse.

**Salidas:** `06_chirps_audit.csv`, `06_chirps_threshold_variation.csv`.

- 31 archivos, 1995–2025, 18 regiones (admin1) × 12 meses, completos (6.696 filas). **No son CHIRPS
  crudo** y no está el código que los generó.
- `p95_flood_mm` y `p10_drought_mm` son **constantes entre años en el 100 % de las combinaciones
  región-mes**: se calcularon sobre todo 1995–2025. Usarlos como umbral en cualquier fecha anterior a
  2025 introduce **look-ahead leakage**.
- `flood_flag` y `drought_flag` **no son binarios** (2.028 valores distintos entre 0 y 1; correlación
  0,835 con `precip > p95`). Su definición no está documentada (¿fracción de píxeles?).
- `precip_mm` está redondeado a milímetros enteros.
- La unidad es admin1, mientras que el outcome candidato es distrito (admin2).

**Conclusión:** no usar estos CSV. Regenerar desde CHIRPS crudo con código versionado en `src/somdisp`,
umbrales calculados solo con la climatología del periodo de entrenamiento y agregación a distrito.

---

## Paso 07 — Llaves espaciales (`07_spatial_keys.py`)

**Para qué sirve:** comprobar si outcome y predictores pueden unirse por distrito.

**Salidas:** `07_district_keys.csv`, `07_name_matching.csv`.

- ETT: 54 nombres de distrito y 43 p-codes OCHA. Los **17 subdistritos de Banadir** (Mogadiscio)
  comparten el p-code OCHA `SO2201`.
- B2 R3: 82 distritos DTM → 65 p-codes OCHA.
- ACLED: 74 nombres admin2, sin p-code.
- Coincidencia ETT → ACLED por nombre normalizado: 36 de 54. No coinciden los 17 subdistritos de Banadir
  y **Baidoa** (problema de grafía).
- **Implicación:** hace falta una tabla de correspondencias versionada (`data/dictionaries/`) y decidir
  si Banadir se trata como una unidad (ADR). Faltan en disco los **límites administrativos** (shapefiles)
  necesarios para agregar los ráster climáticos a distrito.

---

## Paso 08 — Línea de tiempo (`08_timeline.py`)

**Para qué sirve:** ver en un solo eje qué periodos tienen outcome **y** predictores a la vez.

**Salidas:** `08_sources_timeline.png`, `08_sources_timeline.csv`, `08_ett_districts_per_month.csv`.

![Línea de tiempo](../outputs/exploration/08_sources_timeline.png)

Distritos con registros ETT por mes: 23–40 (oct-2023 a ene-2024), 15–22 (abr–sep 2024), 4 (oct–dic
2024), 0 (ene-2025), 25 (feb–jun 2025), 15 (jul-2025), 5 (ago-2025 a feb-2026), 0 (mar–may 2026), 5–13
(jun–sep 2026).

**Solapamiento outcome–predictores en disco:** ACLED termina el 2026-04-24 y CHIRPS derivado en dic-2025.
La campaña ETT de jun-2026 **no tiene predictores en disco**.

---

## Paso 09 — UNHCR PRMN (`09_prmn.py`)

**Para qué sirve:** evaluar la única fuente candidata con una serie **larga** de flujos de desplazamiento
con motivo y distrito de salida y llegada, antes del ADR-0001.

**Datos:** HDX, "Somalia: Internally Displaced Persons (IDPs)" (UNHCR, PRMN), licencia CC BY.
Descargados el 2026-10-03 en `data/raw/UNHCR_PRMN/`:
- `unhcr-prmn-displacement-dataset-1.xlsx`
- `som_prmn_map_data.csv` (resumen para mapa)
- `PRMN_notes_on_methodology.pdf` (nota del productor, feb-2017)

La descripción de HDX dice "January 2016 – October 2022", pero los datos llegan a agosto de 2023.

**Metodología del productor (nota de feb-2017, citas literales):**
- Red de NRC con 39 socios locales: "The level of geographic coverage […] will depend on the local
  security situation and access, and the numbers of partners and of local field staff."
- Fuentes de los registros: entrevistas a hogares en puntos de llegada ("household-level reports") e
  informantes clave en asentamientos ("group reports").
- "PRMN does not […] collect data on fixed IDP numbers": son **flujos**, no stock.
- "The network does not capture all population movements in all areas of Somalia at all times – reports
  of displacement figures can be seen as indicators of potentially larger movements."
- Un solo motivo principal por movimiento.
- "There are periods of time where certain regions will have a reduced monitoring footprint."

**Salidas:**
- `09_prmn_summary.csv`, `09_prmn_reason_by_year.csv`, `09_prmn_monthly_national.csv`
- `09_prmn_arrival_district_month.csv` (exploratorio), `09_prmn_district_coverage.csv`
- `09_prmn_od_structure.csv`, `09_prmn_vs_ett_bay.csv`
- `09_prmn_monthly.png`, `09_prmn_coverage_heatmap.png`

**Resultados:**

| Aspecto | Hallazgo |
|---|---|
| Estructura | Una hoja (`OutputsArrivals`), 62.471 filas. Cada fila es un agregado por semana (`Year Week`), mes, distrito de llegada, distrito de salida, motivo y necesidad prioritaria, con el número de individuos. Hasta 3 filas comparten esa clave (diferencias no explicadas). |
| Periodo | ene-2016 → ago-2023: 92 meses, sin meses vacíos. Hay clave semanal, así que se puede construir una serie semanal. |
| Volumen | 8.602.874 individuos registrados (suma de movimientos, no personas únicas). |
| Motivos | Cuatro categorías estables: `Conflict/Insecurity`, `Drought related`, `Flood`, `Other`. Picos: sequía 2017 (0,89 M) y 2022 (1,18 M); inundaciones 2019–2020 (0,42 M y 0,92 M) y 2023 (0,42 M); conflicto creciente desde 2021 (0,54–0,61 M/año). |
| Ceros | No hay filas con 0: igual que en el ETT, "sin registro" no distingue entre "sin movimiento" y "sin monitoreo". |
| Huella de monitoreo | Distritos de llegada con registros por mes (mediana anual): 27 (2016), 42 (2017), 55 (2018), 51 (2019), 53 (2020), 50,5 (2021), 54 (2022), 52,5 (2023; mínimo 38 en ene-2023). **2016–2017 tiene una huella menor**: la subida del total en esos años mezcla desplazamiento y expansión de la red. |
| Cobertura del panel | 78 distritos de llegada; el 61,2 % de las celdas distrito-mes tiene registro. Distritos con registro en ≥ 90 % de los meses: 14; ≥ 75 %: 29; ≥ 50 %: 49. |
| Panel por llegada o por origen (2018-01 → 2023-08) | Por **distrito de llegada**: 78 distritos, 66,8 % de celdas con registro, 40 distritos con ≥ 75 % de meses (23 con ≥ 90 %). Por **distrito de origen**: 77 distritos, **89,4 %** de celdas con registro, **65** con ≥ 75 % (50 con ≥ 90 %). El lado de origen es mucho más denso porque los orígenes los declaran personas que llegan a puntos monitoreados, aunque el distrito de origen no tenga monitores. Salida: `09_prmn_side_coverage_2018plus.csv`. |
| Origen-destino | Individuos según tipo de movimiento: 60,7 % dentro del mismo distrito, 12,1 % a otro distrito de la misma región, 27,2 % entre regiones. |
| Llaves espaciales | Banadir aparece como un solo distrito (compatible con ACLED). 72 de 78 nombres coinciden con ACLED. No coinciden: Baidoa y Kismayo (grafía), Badhan, Dhahar y Lasqoray (distritos que no están entre los 74 de ACLED), y un valor `0` (registro basura). Aparecen también "Laasqoray" y "Lasqoray" como distritos distintos (posible duplicado por grafía). |
| PRMN frente a ETT Bay | Solapamiento sep-2022 → may-2023 en 4 distritos de Bay, 31 combinaciones distrito-mes. Spearman = 0,24; el total del PRMN es 2,05 veces el del ETT. Las discrepancias cambian de signo según el distrito: Baidoa PRMN ≫ ETT; Diinsoor y Qansax Dheere a finales de 2022, ETT > PRMN. **Los dos instrumentos no cuentan lo mismo** (población objetivo, puntos de monitoreo, recuerdo). Es una comparación exploratoria, sin validez confirmatoria. |

![PRMN mensual](../outputs/exploration/09_prmn_monthly.png)

**Conclusiones del paso:**
1. El PRMN permite un panel **distrito-mes (o semana) 2016–2023** con motivo y origen-destino. Es mucho
   más largo y denso que el ETT, y la huella de la red es razonablemente estable desde 2018.
2. Sigue siendo un proceso de observación intencional (red de monitores, acceso), sin ceros y con un
   cambio de huella en 2016–2017. Habría que modelar la cobertura (p. ej., restringir a distritos con
   registro en ≥ 75 % de los meses, o incluir indicadores de cobertura) y empezar el periodo de análisis
   cuando la huella se estabiliza; ambas cosas son decisiones de ADR.
3. **No es concatenable con el ETT** (no hay solapamiento con el ETT nacional y la concordancia con el ETT
   Bay es baja). Si se usan ambos, deben ser estudios separados.
4. El periodo sep-2023 → 2025 no está en formato tabular público: confirmar con UNHCR Somalia.
5. El 60,7 % de los individuos se mueve dentro del mismo distrito, lo que importa al definir la unidad de
   análisis: un panel por distrito de llegada mezcla movimientos locales y de larga distancia.

---

## Paso 10 — Catálogo de microdatos de ACNUR (`10_unhcr_microdata_catalog.py`)

**Para qué sirve:** comprobar si la biblioteca de microdatos de ACNUR (NADA, con API pública) tiene datos
de desplazamiento para Somalia. **Resultado:** 16 estudios, todos encuestas puntuales (medios de vida,
Banco Mundial, REACH, JIPS) y ninguno del PRMN. No sirven como variable respuesta. Detalle en
`09_FUENTES_DATOS_CANDIDATAS.md`.

---

## Paso 11 — PRMN/PSMN actualizado hasta ago-2026 (`11_prmn_2026.py`)

**Datos:** exportación del tablero Power BI de UNHCR Somalia, descargada por J. A. Achicanoy el
2026-10-03 y guardada en `data/raw/UNHCR_PRMN/powerbi_2026-09/` (hoja `GitHub_XLSX_Dataset_PRMN_202609`).
El tablero se publica en el portal de ACNUR como **"Protection and Solutions Monitoring Network (PSMN)
Somalia"** (dataviz/440, 8-dic-2025), con NRC como socio: el PRMN pasó a llamarse **PSMN**. La fecha
del cambio y si hubo cambios de metodología **no están documentados** en las fuentes consultadas. La
nota de metodología enlazada (doc. 53888) sigue siendo la de feb-2017, ya descargada.

**Salidas:**
- `11_prmn26_summary.csv`, `11_prmn26_vs_hdx_monthly.csv`, `11_prmn26_reason_by_year.csv`
- `11_prmn26_footprint_by_year.csv`, `11_prmn26_side_coverage_2018plus.csv`
- `11_prmn26_vs_ett_national.csv`, `11_prmn26_monthly.png`

| Aspecto | Hallazgo |
|---|---|
| Estructura | 260.253 filas: mes × semana × región/distrito de llegada × región/distrito de salida × motivo × necesidad prioritaria, con el total de individuos y un desglose por sexo y edad. |
| Periodo | **ene-2016 → ago-2026** (128 meses, sin meses vacíos; el nombre de la hoja dice 202609, pero el último mes con datos es ago-2026). 11,89 M de individuos. |
| Motivos | Cuatro categorías (`Drought` sustituye a `Drought related`). Picos: inundaciones de 2023 (1,70 M, Deyr/El Niño, oct–nov), sequía de 2022 (1,18 M) y repunte de sequía en 2025–2026 (0,34 M y 0,56 M en ene–ago). |
| Desglose demográfico | Solo cuadra con el total en el 48 % de las filas (53 % de los individuos). Se recoge en los informes de hogar, no en los de grupo. No usar sin tratamiento. |
| Ceros | 4 filas con 0; en la práctica no se registran ceros. |
| **Revisiones frente a HDX (2016-01 → 2023-08)** | Total −1,7 % (8,46 M frente a 8,60 M). Por año, la diferencia se concentra en **2016 (−26 %**: sequía −60 %, otros −68 %) y es ≤ 2 % desde 2017. El 88 % de las celdas distrito de llegada × mes son idénticas. Solo el 34 % de las celdas mes × motivo coinciden exactamente: hay pequeñas reasignaciones, sobre todo en "otros" y sequía. **La serie se revisa a posteriori**: es un problema de versiones también para la variable respuesta, no solo para los predictores. |
| **Huella de monitoreo** | Distritos de llegada al mes (mediana): 25,5 (2016), 42 (2017), 50–54 (2018–2023), **46,5 (2024), 39,5 (2025), 43 (2026)**. Distritos de origen: 64–70 (2017–2023), **65,5 (2024), 53,5 (2025), 56 (2026)**. Hay una **segunda reducción de cobertura en 2024–2025**, coherente con el cambio a PSMN o con recortes, que habrá que confirmar. |
| Panel 2018-01 → 2026-08 | Llegada: 63,2 % de celdas con datos, 31 distritos con ≥ 75 % de meses. **Origen: 84,2 %, 58 distritos con ≥ 75 %** (38 con ≥ 90 %). |
| PRMN frente a ETT nacional (oct-2023 →) | 269 combinaciones distrito de llegada × mes en 30 distritos. **Spearman = 0,12**; el total del PRMN es 1,88 veces el del ETT. Los dos instrumentos casi no coinciden en el lado de llegada. |

![PRMN 2016–2026](../outputs/exploration/11_prmn26_monthly.png)

**Conclusiones del paso:**
1. La exportación del PSMN **sustituye a la versión de HDX** como candidata principal: misma estructura
   básica, tres años más y solapamiento completo con el ETT nacional.
2. El periodo de huella estable es **2018–2023**. Desde 2024 la cobertura baja (sobre todo en 2025), así
   que 2024–2026 debe tratarse como un **régimen de observación distinto**: periodo de prueba o análisis de
   sensibilidad con indicadores de cobertura, nunca mezclado sin más con el entrenamiento.
3. Hay revisiones retrospectivas de la propia variable respuesta. Hay que **guardar cada descarga como
   versión** (no sobrescribir) y documentar qué versión se usa en el pre-registro.
4. La baja concordancia con el ETT (0,12 en llegada) refuerza que no son concatenables; compararlos es en
   sí un resultado (capítulo de medición o artículo P1).

---

## 10. Implicaciones para el diseño (para decidir mediante ADR, no decididas aquí)

1. **No existe** en disco una serie DTM mensual por distrito 2015–2024 con causa y origen-destino. Lo
   que existe es: (a) stock 2016–17 con cobertura creciente; (b) instantáneas de stock B2; (c) llegadas
   semanales ETT desde oct-2023 en una muestra intencional y cambiante de distritos.
2. **Opciones para el outcome (ADR-0001):**
   - **A.** Llegadas ETT por distrito y semana (o quincena/mes), restringidas a los distritos con
     cobertura casi continua (5 núcleo; ~25 en feb–jun 2025). Pregunta reformulada: *predecir llegadas a
     centros urbanos de recepción*, con n pequeño y del lado del destino.
   - **B.** Construir señales por distrito de origen a partir de `Somalia District of Origin`. Solo es
     el origen de la mayoría, así que está sesgado.
   - **C.** UNHCR PRMN/PSMN: serie mensual o semanal de flujos **2016 → ago-2026**, con motivo y
     origen-destino (Pasos 09 y 11). Huella estable en 2018–2023 y reducida desde 2024. No es concatenable
     con el ETT.
   - **D.** Usar B2 únicamente como exposición o denominador.
3. **El proceso de observación forma parte del problema.** La cobertura ETT depende de financiación,
   acceso y de que haya crisis. La ausencia de ceros y la selección de distritos generan datos faltantes
   no aleatorios (MNAR). Cualquier métrica de equidad del error debe separar el error del modelo del
   sesgo de observación.
4. **Leakage identificado:** umbrales CHIRPS de todo el periodo; vintage única de ACLED; "majority origin"
   y causa atribuidas a posteriori por informantes clave.
5. **Conjunto de prueba:** todo lo que hay en disco ya ha sido inspeccionado **a nivel de cobertura y
   totales** en esta auditoría (no se ha examinado la relación outcome–predictor). El pre-registro debe
   declararlo. La opción más limpia es un test **prospectivo** con semanas ETT publicadas después de la
   congelación.
6. **Fuentes que faltan en disco** y que el documento base da por disponibles: IPC/FSNAU, WorldPop/GHSL,
   NDVI (MODIS/Sentinel), ERA5, SPI/SPEI, mapas de inundación SAR, OSM/accesibilidad, límites
   administrativos. Cada una necesita entrada en `docs/02_VERIFIED_SOURCES.md` (URL, versión, fecha de
   acceso y licencia).

---

## 11. Cambios necesarios en documentos existentes

| Documento | Qué cambiar | Por qué (evidencia) |
|---|---|---|
| `thesis/chapters/00_documento_base_v2026-03.md` (ahora `…v2026-10.md`) §3.2 | Eliminar la afirmación de un DTM con "registros mensuales desde 2015" por distrito, causa y origen-destino; marcar como no verificada la cifra de proyecciones DTM 2025. | Pasos 02–04 |
| ídem §5.2 | Reescribir las fuentes: el DTM son varios instrumentos; CHIRPS en disco es derivado y por admin1; IPC, WorldPop, NDVI, OSM y SAR no están en disco. | Pasos 01, 06, §10.6 |
| ídem §5.4 (nota) | El cálculo ~74 × 120 = 8.880 observaciones no es alcanzable. | Paso 03 (21,7 % de celdas; 5 distritos casi continuos) |
| ídem §5.5 | El walk-forward 2015–2021 / 2022–2024 y el leave-one-event-out "sequía 2022" no son viables con el outcome ETT. | Pasos 03, 08 |
| ídem §5.6 | La equidad "por zona de control de Al-Shabaab" no tiene fuente; B2 R3 ofrece "Presence of AS" como motivo de inaccesibilidad (proxy de observación). | Paso 04-C |
| ídem §6.1–6.2 | Retirar los hallazgos anticipados ("se espera confirmar…", "demostrando…"). | `CLAUDE.md` regla 1; instrucciones §14–15 |
| `docs/00_PROJECT_CHARTER.md` | Propósito "pronósticos a 1–3 meses": condicionar al outcome que se elija; brecha 2 ("granularidad subnacional del DTM"): matizar (granularidad intencional, no exhaustiva); O1 y H2 dependen de la causa atribuida a la mayoría. | Pasos 02–03 |
| `docs/02_VERIFIED_SOURCES.md` | Añadir una tabla de **fuentes de datos** (DTM por instrumento, ACLED, CHIRPS) con URL de descarga, fecha de acceso, versión y licencia. | Paso 01 (no hay metadatos de procedencia) |
| `docs/04_METHODS_ML_METRICS.md` | Añadir a "qué NO prometer": serie 2015–2024, flujos O-D completos, cobertura nacional y ceros observados. | Pasos 03–04 |
| `docs/05_REPRODUCIBILITY.md` | CHIRPS debe regenerarse desde la fuente con código; ACLED requiere una política de vintage. | Pasos 05–06 |
| `docs/06_PREREGISTRATION.md` | Declarar qué datos ya se inspeccionaron (esta auditoría) y valorar un test prospectivo. | §10.5 |
| `README.md` | Las fuentes listadas (IPC/FSNAU, WorldPop) no están en disco; añadir `legacy/` y `scripts/exploration/` al cuadro de estructura. | Pasos 0, 01 |
| `legacy/.../Reporte_Final.md` | Su conclusión de 2017 como "golden dataset" con un panel región × mes no se sostiene: la cobertura pasa de 9 a 61 distritos. No usar. | Paso 04-A |

> **Estado (2026-10-03):** cambios aplicados en `thesis/chapters/00_documento_base_v2026-10.md`, `00_PROJECT_CHARTER.md`,
> `02_VERIFIED_SOURCES.md`, `04_METHODS_ML_METRICS.md`, `05_REPRODUCIBILITY.md`, `06_PREREGISTRATION.md`, `README.md` y `CLAUDE.md`.
> `legacy/` no se modifica (material no confiable).

## 12. Pendientes técnicos

- Leer las hojas "Data collection week" del ETT para reconstruir la cobertura (asentamientos evaluados
  por semana) y separar "no evaluado" de "cero".
- Decidir si se reorganiza `data/raw` por instrumento y después generar `data/MANIFEST.sha256`.
- Obtener límites administrativos y una tabla de correspondencias de distritos versionada.
- Verificar el salto de eventos ACLED en 2025 con la documentación metodológica de ACLED.
- Registrar la procedencia (URL y fecha) de cada archivo DTM.
