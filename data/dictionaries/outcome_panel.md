# Diccionario — `data/processed/outcome_panel.csv`

Variable respuesta de la tesis (ADR-0001, ADR-0002, ADR-0003). Una fila por distrito de **origen** × mes.
Generado por `somdisp.outcome.build_outcome_panel` (antes `scripts/analysis/build_outcome_panel.py`).
Fuente: exportación PSMN de ACNUR (sha256 en `config.yaml`). 76 distritos × 128 meses (2016-01 → 2026-08).

| Columna | Tipo | Definición | Notas |
|---|---|---|---|
| `district` | texto | Clave armonizada del distrito de origen (`somdisp.districts.key`) | Banadir = un solo distrito |
| `month` | texto `YYYY-MM` | Mes de reporte PSMN (`Month End`) | |
| `period` | texto | `sensitivity` 2016–17 · `development` 2018–23 · `test_V2` 2024-01→2026-08 | ADR-0001 |
| `in_S2` | booleano | Pertenece al conjunto principal S2 (52 distritos estables) | ADR-0002 |
| `exposure_back3` | real [0, 1] | Exposición de detección E[o,t] = Σ_d w[o,d]·activo[d, t−2..t]; pesos w de 2018–2023 | Solo pasado; 0 si el origen no tuvo salidas en 2018–23 |
| `observed_record` | booleano | PSMN tiene ≥ 1 registro con este origen y mes | |
| `y` | real ≥ 0 o vacío | Personas desplazadas desde el distrito en el mes. Si no hay registro: 0 si E ≥ 0,8; **vacío (faltante)** si E < 0,8 | Regla R2 (ADR-0002) |
| `y_conflict`, `y_drought`, `y_flood`, `y_other` | real o vacío | `y` por grupo de motivo declarado | Misma máscara de faltantes que `y` |
| `spike_threshold` | real o vacío | p90 de `y` observado en 2018–2023 del distrito, si tiene ≥ 48 meses observados | ADR-0003 |
| `spike` | 0/1 o vacío | 1 si `y` > `spike_threshold` | Vacío si falta `y` o el umbral |

**Advertencias.** `y` es desplazamiento *reportado por la red*, no desplazamiento total. Su cobertura cambia en 2024–2026
(ver `docs/07`, Paso 11). Ningún valor del periodo `test_V2` se usa para pesos, umbrales ni ajuste.
