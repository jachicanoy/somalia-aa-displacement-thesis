# Diccionario — `outputs/adr0002/origin_detection_exposure.csv`

Observabilidad de cada distrito de origen a través de la red de llegadas (ADR-0002). Generado por
`somdisp.outcome.detection_exposure`.

| Columna | Definición |
|---|---|
| `district` | Origen con salidas registradas en 2018–2023 (los demás no tienen pesos) |
| `month` | `YYYY-MM` |
| `exposure_same` | Σ_d w[o,d]·activo[d,t] (actividad del mismo mes; descriptivo) |
| `exposure_back3` | Σ_d w[o,d]·activo[d, t−2..t] (ventana solo pasada; **es la que usa la regla**) |
| `period` | `sensitivity_2016_17`, `development_2018_23`, `test_2024_26` o vacío |

w[o,d] = proporción de las personas salidas de o en 2018–2023 que fueron registradas en d. Los pesos no cambian si se
añaden datos posteriores a 2023 (prueba `tests/test_outcome_rule.py`).
