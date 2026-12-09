# 01 — Estado del proyecto

> Fuente de verdad del estado. Actualizar al cierre de cada sesión (fecha, qué cambió, siguiente paso).

**Última actualización:** 2026-12-08

## Hecho
- Repositorio creado desde cero: reglas (`CLAUDE.md`), documentos de gobierno, estructura de código y datos.
- Cuerpo de la tesis (versión marzo 2026) incorporado en `thesis/` como punto de partida.
- **Paso 0 — Auditoría de `data/raw` (2026-10-03).** Reinicio desde cero: el material previo se trasladó a
  `legacy/` (no confiable, ignorado por git). Scripts en `scripts/exploration/` (01–08); salidas en
  `outputs/exploration/`. Documentación: `07_AUDITORIA_DATOS_RAW_TECNICO.md` (paso a paso) y
  `08_AUDITORIA_DATOS_RAW_RESUMEN.md` (no técnico).
  Hallazgo central: no existe una serie DTM homogénea 2015–2024; el único outcome candidato con causa es
  el ETT nacional (oct-2023 →), con cobertura intencional y cambiante y sin ceros registrados.

- **Revisión documental (2026-10-03).** Documento base reescrito como `thesis/chapters/00_documento_base_v2026-10.md`
  (sustituye a v2026-03; marcadores `[VERIFICAR]`/`[SOSPECHOSA]`; cap. 6 = interpretaciones pre-declaradas).
  Actualizados `00_PROJECT_CHARTER`, `02_VERIFIED_SOURCES` (literatura + procedencia de datos + cifras), `04_METHODS`,
  `05_REPRODUCIBILITY`, `06_PREREGISTRATION` (§0 datos ya inspeccionados), `README`, `CLAUDE.md`.
- **PRMN descargado y auditado (2026-10-03)** — `data/raw/UNHCR_PRMN/`, `scripts/exploration/09_prmn.py`, Paso 09 en `07_…TECNICO.md`.
  Corrección: el ETT Bay termina el 2023-05-17 (no el 2023-08-02); fechas mezcladas ahora con `parse_mixed_dates`.
- **Fuentes candidatas** documentadas en `09_FUENTES_DATOS_CANDIDATAS.md` (PRMN en HDX ene-2016 → ago-2023, CC BY).

- **Normativa ULoyola (2026-10-03).** Formato: **monografía**. Requisitos, estructura exigida y su
  equivalencia con el documento base en `10_NORMATIVA_TESIS_ULOYOLA.md`; plantillas y formularios en
  `docs/uloyola/`. Registro de uso de IA (para el documento 1I) en `11_REGISTRO_USO_IA.md`.

- **PRMN/PSMN hasta ago-2026 (2026-10-03).** Exportación del tablero PSMN en `data/raw/UNHCR_PRMN/powerbi_2026-09/`,
  auditada (`11_prmn_2026.py`, Paso 11): revisiones frente a HDX (sobre todo 2016), huella reducida en 2024–2025,
  Spearman 0,12 frente al ETT nacional. Catálogo de microdatos de ACNUR revisado (Paso 10): sin datos de flujos.

- **ADR-0001 redactado (2026-10-05)** — `docs/decisions/ADR-0001-variable-respuesta.md`; `config/config.yaml` actualizado.

- **Marco AA Somalia (2026-10-05).** Síntesis de documentos FAO/WFP/SoDMA/SWALIM en `12_MARCO_AA_SOMALIA.md`
  (originales en `docs/referencias_aa/`, fuera de git). Hallazgos: tablero EW-EA de FSNAU (22 indicadores × distrito × mes
  desde 2016) como fuente de predictores; triggers oficiales sin verificación formal (posible artículo); las activaciones
  de AA desde oct-2023 deben registrarse como covariable; el mes puede ser demasiado grueso para inundaciones.

## Siguiente paso (fase de desarrollo, desde 2026-12-08)

Indicación de la dirección en el último seguimiento: **centrarse en el desarrollo**. Orden propuesto (pendiente de
confirmación del autor, paso a paso):

1. **D1 — Consolidación y limpieza del pipeline (O1, O2).** Pasar la lógica de `scripts/analysis` y
   `scripts/predictors` a `src/somdisp` (lectura PRMN/PSMN, regla R2, panel S2, agregación a distrito), con pruebas
   `pytest` de la regla cero/faltante, de las fechas de disponibilidad (sin leakage) y de los cruces de distritos;
   generar `data/MANIFEST.sha256` y diccionarios de datos. Resolver Badhan/Dhahar.
2. **D2 — Completar predictores del ADR-0004 + enmienda 1** con fecha real de publicación: vegetación (eVIIRS/MODIS),
   humedad del suelo y temperatura (ERA5-Land), IPC (HDX), precios WFP, población (WorldPop), zonas de medios de vida;
   nueva extracción de ACLED.
3. **D3 — Matriz de diseño "as-of"** (origen t, latencia L = 2, h = 2) para V1 y V2, con prueba automática de que
   ninguna variable usa información posterior al origen.
4. **D4 — Congelar el pre-registro** (`06_PREREGISTRATION.md`) con etiqueta fechada.
5. **D5 — Escalera M1 → M2 → M3 solo en V1**; elegir una especificación confirmatoria.
6. **D6 — Evaluación V2 una sola vez**; V3 como réplica prospectiva.

En paralelo: manuscrito de P1; búsqueda en Scopus/WoS (incluir Tárraga et al. 2024, Jetson, UNHCR/LIST);
guardar cada mes la descarga PSMN. Decisión abierta: usar las proyecciones DTM-DRC como comparador exploratorio en V3
(requeriría enmienda previa al ADR-0003).

### Pendientes heredados (no bloquean el desarrollo)
- Visto bueno formal de la dirección a ADR-0001–0004 (confirmar si se dio en la reunión).
- Respuesta de ACNUR sobre PRMN → PSMN; solicitudes a FSNAU/SWALIM.
- Subir el repositorio a GitHub (remoto sin configurar).

### 2026-10-05 (tarde) — P1: concordancia y búsqueda bibliográfica

- Concordancia PRMN–ETT calculada con el protocolo de P1 §4.3 (resultados en P1 §4.6 y `outputs/p1/`):
  Spearman 0,23 (n = 313) en la intersección; ≈ 0 con relleno de ceros. Concordancia baja y heterogénea por distrito.
- Búsqueda OpenAlex: 2.021 registros, 15 relevantes (`outputs/p1/literature/screened_relevant.csv`). Ninguna
  comparación cuantitativa PRMN–DTM encontrada. Pendiente: Scopus/WoS y metodología IDMC.
- Siguiente: correo a ACNUR sobre licencia y metodología del PSMN (pendiente de confirmación del autor).
- 2026-10-05: correo enviado a ACNUR Somalia (evidencia). PSMN tratado como dato público, CC BY con atribución (HDX
  `somalia-internally-displaced-persons-idps` es CC BY, verificado vía API). P1 ya no está bloqueado por licencia.
- 2026-10-05: ADR-0002 en borrador (`docs/decisions/ADR-0002-cobertura-ceros-distritos.md`; script
  `scripts/analysis/adr0002_coverage.py`, salidas en `outputs/adr0002/`). Propuesta: regla R2 por exposición de
  detección (umbral 0,8, a priori), conjunto S2 de 52 distritos estables en desarrollo, mensual principal.
- 2026-10-05: **ADR-0002 aceptado** por el doctorando (pendiente dirección). Regla R2 (E ≥ 0,8), conjunto S2 de 52
  distritos (`config/district_set_S2.csv`), mensual principal. Implementado en `config/config.yaml`.
- 2026-10-05: ADR-0003 en borrador (`docs/decisions/ADR-0003-horizonte-validacion.md`): origen = inicio de mes t,
  latencia L = 2, horizontes 1–3, validación V1/V2/V3 (V3 prospectiva desde 2026-09), referencias B0–B3, métrica
  principal MAE-log1p con habilidad frente a B3. Pendiente de decisión del doctorando.
- 2026-10-05: **ADR-0003 aceptado** con cuatro ajustes (h = 2 único principal; métricas jerárquicas MAE-log1p →
  Brier pico; V2 confirmatoria y V3 replicación; umbral de pico con ≥ 48 meses). Aplica a la tesis y a P2, no a P1.
  Pasado a `config.yaml` (bloque `prediction`) y a `06_PREREGISTRATION.md` §1, §2, §3 y §5.
- 2026-10-05: panel de la variable respuesta construido (`scripts/analysis/build_outcome_panel.py` →
  `data/processed/outcome_panel.csv`, `spike_thresholds.csv`). S2 en desarrollo: 1,3 % faltante, 7,1 % ceros;
  en V2: 12,1 % faltante, 12,2 % ceros. Los 52 distritos S2 tienen umbral de pico propio (≥ 48 meses). Sin modelos
  ni métricas. P2 añadido como idea en `03_PUBLICATION_PLAN.md`.
- 2026-10-05: referencias B0–B3 evaluadas en V1 (`scripts/analysis/baselines_v1.py`, `outputs/baselines_v1/`;
  solo objetivos ≤ 2023-12). **Diagnóstico:** con NB2 y alpha global (2–10) la mediana predictiva cae muy por
  debajo de la media, y el MAE-log1p de la mediana queda dominado por la dispersión (B2 3,7; B3 2,4), no por la
  precisión. Con la media como punto, B0–B3 quedan casi iguales (1,68–1,75). Cobertura 80 % de 0,67–0,86.
  Pendiente de decisión del doctorando: cambiar la distribución predictiva (enmienda al ADR-0003) antes de seguir.
- 2026-10-05: ADR-0003 enmienda 1 (t de Student en log1p con escala por distrito y volatilidad; evento "inicio de
  pico"; métricas de cola). Referencias recalculadas en V1 (h = 2, bootstrap 200): MAE-log B0 1,68 · B1 1,63 ·
  B2 1,49 · B3 1,46; B3 ≈ B2 (habilidad de B2 frente a B3 −0,015, IC [−0,045; 0,012]). En inicios de pico el error
  se duplica (MAE-log ≈ 3) y el Brier del inicio es 0,57–0,70: las referencias no anticipan picos. Cobertura 80 %
  de B3 = 0,67 (subcobertura). Pendiente: calibrar la escala con residuos fuera de muestra.
- 2026-10-05: ADR-0003 enmienda 2: escala calibrada con residuos fuera de muestra; corrida final de B0–B3 en V1
  (bootstrap 1.000; L = 2 y L = 3) en `outputs/baselines_v1/`. Ninguna referencia cumple el criterio de calibración
  fijado; las cuatro subestiman la cola superior (decil PIT superior 0,14–0,18), lo que se reporta como limitación.
  B2 supera a B3 en Brier y CRPS; empate en MAE-log. **Pendiente:** elegir el comparador de V2 antes del ADR-0004.
- 2026-10-05: ADR-0003 enmienda 3: comparadores fijados (MAE-log → B3; Brier del pico → B2). **Referencias B0–B3
  congeladas.** Siguiente: ADR-0004 (escalera de modelos e inventario de predictores con disponibilidad temporal).
- 2026-10-05: ADR-0004 en borrador (`docs/decisions/ADR-0004-modelos-predictores.md`): familias F1–F5 con
  disponibilidad temporal, climatología CHIRPS 1981–2017, escalera M1 lineal → M2 jerárquico → M3 LightGBM con la
  capa de escala común, una sola especificación confirmatoria elegida en V1. Pendiente de decisión del doctorando.
- 2026-10-05: **ADR-0004 aceptado** por el doctorando. Inicio de la construcción de predictores (COD-AB, CHIRPS).
- 2026-10-05: predictores F1 y F3 construidos (sin relacionarlos con la variable respuesta): COD-AB → 76 claves
  PRMN; CHIRPS 1981–2026 por distrito (latencia medida de 9–26 días → entra hasta t−2); ACLED 2015–2026-03 por
  distrito y tipo. Pendiente de verificar los distritos padre de Badhan y Dhahar.
- 2026-10-12: ADR-0004 enmienda 1 (vegetación, humedad del suelo, temperatura, ENSO/IOD).
- 2026-10-12: documento de tesis v2026-10b (Markdown y Word en thesis/word/) con bibliografía verificada; presentación de seguimiento (marca 3iS, logo ULoyola).

- 2026-12-08: **bibliografía integrada.** Inventario y clasificación de `docs/bibliografia/` (43 archivos) y búsqueda
  web sobre desplazamiento asociado a clima/amenazas → `13_ESTADO_ARTE_2026-12.md`; 17 referencias nuevas verificadas en
  Crossref y 11 pendientes (`02_VERIFIED_SOURCES.md` §A3). Hallazgos: Tárraga et al. (2024, iScience) usa PRMN por
  distrito con casi los mismos predictores (descubrimiento causal, sin evaluación fuera de muestra); UNHCR/LIST
  pronostica desplazamiento por inundación con PSMN (sin artículo publicado localizado); DTM-DRC publica proyecciones
  trimestrales por distrito. El bloque latinoamericano de la carpeta queda fuera de alcance. El portal DTM de rutas
  migratorias es migración internacional: no se usa. La tesis pasa a fase de desarrollo (ver "Siguiente paso").
- 2026-12-08: **D1 completado** (`docs/14_D1_CONSOLIDACION_PIPELINE.md`). Paquete `src/somdisp` comentado línea a línea;
  `scripts/pipeline/d1_rebuild_and_verify.py` reproduce exposición, panel, umbrales y ACLED (y y máscara idénticas;
  diferencias de 1e-16 en la exposición por plataforma); 18 pruebas pytest en verde, incluida la de leakage con datos
  reales; `data/MANIFEST.sha256` (86 archivos); diccionarios en `data/dictionaries/`; coordenadas de Badhan y Dhahar con
  fuente (padres sin cambios). Datos nuevos detectados: CHIRPS hasta oct-2026 (ruta nueva en el CHC), IPC en HDX
  (2026-11-26), precios WFP (2026-11-22), COD-AB actualizado (2026-12-08). Siguiente: D2.
- 2026-12-08: **D2, bloque F4 construido** (ADR-0004, nota de implementación 2). Decisiones del doctorando: A1 (FEWS NET
  como serie única de inseguridad alimentaria, solo Outlooks), B1 (mediana regional por artículo para distritos sin
  mercado), C (disponibilidad R + 2). Precios WFP de HDX descartados (terminan en 2021-11); precios FSNAU obtenidos de la
  API pública de FEWS NET (2002 → 2026-10). Módulo `somdisp.fewsnet`, script `scripts/pipeline/d2_build_f4.py`, 21 pruebas
  en verde. Limitación: 53–71 % de los precios distrito-mes son regionales. Siguiente en D2: CHIRPS al paquete (ruta nueva,
  hasta oct-2026), vegetación, humedad del suelo, temperatura, población y zonas de medios de vida; nuevas descargas de
  PSMN y ACLED (manuales).
- 2026-12-08: **D2, clima y estáticas.** CHIRPS migrado a `somdisp.chirps` (regresión exacta; ahora hasta 2026-10).
  Covariables estáticas: WorldPop 2017 y zonas de medios de vida FEWS NET 2015 (`static_district.csv`). 25 pruebas en verde.
  Pendiente en D2: vegetación (NDVI), humedad del suelo y temperatura (ERA5-Land o CHIRTS-ERA5); descargas manuales de PSMN
  (sep–nov 2026) y ACLED (instrucciones en `docs/15_DESCARGAS_MANUALES.md`).
- 2026-12-09: **D2 completado.** Descargas del doctorando verificadas e integradas: ERA5-Land y NDVI (GEE), ACLED
  (2026-12-09) y PSMN (2026-12-09). **ACLED: la tabla de octubre contaba dos veces la mayoría de los eventos** (duplicados en
  la extracción de abril); corregido y reconstruido. PSMN: revisiones ≤ 1 % en 3 meses recientes. 27 pruebas en verde.
  Predictores listos en `data/interim/predictors/`: CHIRPS, ERA5-Land, NDVI, ACLED, FEWS NET, precios FSNAU, estáticas.
  Siguiente: D3 (matriz de diseño as-of con anomalías sobre climatologías previas a 2018).
- 2026-12-09: **D3 completado** (`docs/16_D3_MATRIZ_DISENO.md`). Matriz `data/processed/design_matrix_asof.csv`:
  76 distritos × 108 orígenes (2018-01 → 2026-12), 58 predictores, sin variable objetivo. 0 violaciones de corte en 9
  familias; invariancia por truncamiento comprobada; variables de historia idénticas a B0–B3. ONI actualizado (SON-2026);
  DMI detenido en may-2026 (cubre V2, no V3). Siguiente: D4 (congelar el pre-registro), requiere revisión del doctorando.
- 2026-12-09: **ENSO e IOD actualizados y D3 recalculado.** ONI hasta SON-2026; DMI recalculado con ERSSTv5 para toda la
  serie (la fuente HadISST de PSL estaba detenida en may-2026), corte t−2. D3: 0 violaciones; el DMI cubre ya V3.
- 2026-12-09: **D4 preparado.** `docs/06_PREREGISTRATION.md` v0.9 (`READY_FOR_FREEZE`): pregunta e hipótesis, conjuntos
  V1–V3, predictores y decisiones de construcción, modelos M1–M3 con rejillas, regla de selección en V1, métricas,
  sensibilidades e interpretaciones pre-declaradas. Decisión: **no congelar hasta la reunión con la dirección del
  2026-12-10**, para incorporar sus observaciones sin enmiendas. Material de la reunión: `docs/17_REUNION_DIRECCION_2026-12-10.md`.
