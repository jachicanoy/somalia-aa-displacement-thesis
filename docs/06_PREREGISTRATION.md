---
status: DRAFT
version: 0.1
frozen_on: null
frozen_commit: null
---

# 06 — Pre-registro de la validación fuera de muestra

> Se completa y congela ANTES de ajustar cualquier modelo. Al congelar: `status: FROZEN`, fecha, commit y tag git.

## 0. Datos ya inspeccionados antes del pre-registro
Auditoría del 2026-10-03 (`07_AUDITORIA_DATOS_RAW_TECNICO.md`). Se inspeccionaron todos los archivos de
`data/raw` a nivel de estructura, cobertura (distritos y semanas), totales de llegadas por release y por
causa, y precisión y latencia de ACLED. **No** se examinó la relación entre predictores y variable
respuesta ni se ajustó ningún modelo. Por tanto, ningún dato hoy en disco es "no visto" en sentido
estricto. Se valora como conjunto de prueba principal un **test prospectivo** (semanas publicadas tras la
congelación).

## 1. Conjunto de prueba (qué datos y por qué no se tocan antes)

Según ADR-0003: **V2** (orígenes 2024-01 → 2026-08) es la evaluación confirmatoria principal. Se inspeccionó solo
de forma descriptiva (cobertura y totales, §0); no se ha relacionado con predictores ni se ha calculado sobre ella
ninguna métrica de modelo. **V3** (meses publicados desde 2026-09, mínimo 12) es replicación preregistrada. Ningún
modelo, ni las referencias B0–B3, se evalúa en V2 antes de congelar este documento.
## 2. Unidad espacial y temporal

Distrito de origen × mes; conjunto S2 de 52 distritos y regla de cero por exposición de detección (ADR-0002,
`config/district_set_S2.csv`).
## 3. Variable respuesta y horizonte

Individuos desplazados por distrito de origen y mes (PRMN/PSMN; ADR-0001). Origen al inicio del mes t, variable
respuesta disponible hasta t−2. **Horizonte principal h = 2**; secundarios h = 1 y 3; exploratorios 4–6 (ADR-0003).
## 4. Lista cerrada de transformaciones
## 5. Umbrales de éxito

Prueba jerárquica en V2, h = 2: (1) habilidad MAE-log1p frente a B3 > 0 con IC95 bootstrap de bloques por encima
de 0; (2) solo si (1) se cumple, Brier skill score del evento pico frente a B2 > 0 (comparador por métrica, ADR-0003 enmienda 3) con el mismo criterio.
## 6. Interpretaciones pre-declaradas (positivo / mixto / negativo)
