# Diccionario — `data/interim/predictors/fewsnet_classification_district_report.csv`

F4. Clasificación compatible con IPC de FEWS NET por distrito y Outlook (feb, jun, oct; 2016-10 → 2026-10).
Ver ADR-0004, nota de implementación 2.

| Columna | Definición |
|---|---|
| `district` | Clave armonizada (76 distritos PRMN) |
| `report_month` | Mes del Outlook |
| `available_from` | Primer origen que puede usarlo (= `report_month` + 2) |
| `cs_max_phase`, `ml1_max_phase`, `ml2_max_phase` | Fase máxima entre las unidades zona×distrito: situación actual, proyección 0–3 meses, 4–7 meses |
| `cs_share_p3`, `ml1_share_p3`, `ml2_share_p3` | Proporción (no ponderada) de unidades en fase ≥ 3 |
| `n_units` | Unidades zona×distrito del distrito |
| `ipc_scale` | Versión del protocolo (IPC 2.0, 3.0, 3.1) |
| `source` | `own` o `parent:badhan` (Laasqoray y Dhahar) |

Advertencia: FEWS NET es compatible con IPC, pero no es el análisis de consenso del IPC oficial.
