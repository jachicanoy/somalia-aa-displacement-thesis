# 01 — Estado del proyecto

> Fuente de verdad del estado. Actualizar al cierre de cada sesión (fecha, qué cambió, siguiente paso).

**Última actualización:** 2026-10-03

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

## Siguiente paso
0. Consultar a UNHCR Somalia/NRC: fecha y cambios de método PRMN → PSMN, causas de la menor cobertura en 2024–2025 y licencia de la exportación.
1. Visto bueno de la dirección al ADR-0001; después, ajustar O1 y §5.2 del documento base y `04_METHODS`.
2. ADR-0002: unidad espacial (tratamiento de Banadir) y resolución temporal; tabla de correspondencias de distritos.
3. Verificar referencias y cifras marcadas en el documento base (`02_VERIFIED_SOURCES.md`).
4. Reconstruir la cobertura ETT desde las hojas "Data collection week" (separar ceros de "no evaluado").
5. Registrar la procedencia (URL, fecha, licencia) de cada archivo en `02_VERIFIED_SOURCES.md`; obtener límites administrativos y CHIRPS crudo.
6. Reorganizar `data/raw` por instrumento (si se aprueba) y generar `data/MANIFEST.sha256`.
7. Revisar `03_PUBLICATION_PLAN.md`: un artículo JCR temprano y 2 congresos internacionales (requisito del DAD para el depósito).
8. Pedir a FSNAU el histórico del tablero EW-EA y a SWALIM las series de CDI y de aforos (ver `12_MARCO_AA_SOMALIA.md` §3).
9. Subir el repositorio a GitHub (el remoto aún no está configurado en local).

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
