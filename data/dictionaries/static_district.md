# Diccionario — `data/interim/predictors/static_district.csv`

F4 estática (ADR-0004). Una fila por distrito PRMN (76). Generado por `scripts/pipeline/d2_build_static.py`.

| Columna | Definición |
|---|---|
| `district` | Clave armonizada |
| `pop_2017` | Población WorldPop 2017 (1 km, ajustada a ONU): suma de píxeles con centro en el distrito |
| `area_km2` | Superficie del polígono COD-AB (Albers equivalente para África) |
| `pop_density_2017` | `pop_2017` / `area_km2` |
| `source` | `own` o `parent:<distrito>` (Badhan, Dhahar: valores del padre, población incluida) |
| `lhz_dominant_code`, `lhz_dominant_name` | Zona de medios de vida FEWS NET (SO_LHZ_2015) de mayor superficie en el distrito |
| `lhz_dominant_system`, `lhz_dominant_share` | Sistema de vida de esa zona (pastoral, agropastoral, ribereño, urbano) y su proporción de superficie |
| `lhz_share_pastoral`, `lhz_share_agropastoral`, `lhz_share_riverine`, `lhz_share_urban` | Proporción de superficie por sistema |

Advertencias: 2017 es el último año previo al desarrollo (ninguna información posterior). WorldPop 2000–2020 se modeló
retrospectivamente (publicado en 2020). El atributo `zone_type` de la API de FEWS NET es incoherente con los nombres de
las zonas y no se usa: el sistema se fija en `somdisp.static.LIVELIHOOD_SYSTEM`. Las proporciones son de superficie,
no de población.
