# Diccionario — `data/interim/predictors/acled_district_month.csv`

Familia F3 (conflicto, ADR-0004). Extracción ACLED del **2026-12-09**; meses 2015-01 → 2026-11 (último mes completo). Eventos **sin duplicados**
(`event_id_cnty`): la tabla de octubre, construida con la extracción de abril, contaba dos veces la mayoría de los eventos
(archivada como `acled_district_month_2026-10_DUPLICATED.csv`).
Generado por `somdisp.acled.build_acled_district_month`.

| Columna | Definición |
|---|---|
| `district`, `month` | Clave armonizada (admin2 de ACLED) y mes calendario del evento |
| `ev_battles`, `ev_vac`, `ev_explosions`, `ev_strategic`, `ev_protests`, `ev_riots` | Nº de eventos por tipo (`vac` = violencia contra civiles) |
| `fatalities` | Víctimas mortales reportadas |
| `ev_total` | Suma de eventos |

Mes sin eventos = 0 explícito. Badhan y Dhahar copian a su distrito padre (Ceerigaabo, Laasqoray).
**Una sola versión y revisiones tardías (mediana 1.199 días): todo aporte de F3 es una cota optimista.**
