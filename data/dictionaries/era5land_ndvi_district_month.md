# Diccionario — `era5land_district_month.csv` y `ndvi_district_month.csv` (`data/interim/predictors/`)

F1 ampliada (ADR-0004, enmienda 1). Exportados de Google Earth Engine (`scripts/gee/d2_era5land_modis_by_district.js`,
media de píxeles con centro en el distrito) y convertidos con `somdisp.gee`.

**ERA5-Land** (`ECMWF/ERA5_LAND/MONTHLY_AGGR`, 11 km; 1981-01 → 2026-11)

| Columna | Definición |
|---|---|
| `sm_0_7` | Humedad volumétrica del suelo 0–7 cm (m³/m³) |
| `sm_0_28`, `sm_0_100` | Humedad ponderada por espesor de capa (7, 21, 72 cm) para 0–28 y 0–100 cm |
| `t2m_c`, `t2m_max_c` | Temperatura media a 2 m y media de las máximas diarias (°C) |

**NDVI** (`MODIS/061/MOD13A3`, 1 km; 2000-02 → 2026-11)

| Columna | Definición |
|---|---|
| `ndvi` | NDVI mensual medio (factor 0,0001 aplicado) |
| `ndvi_pixels` | Píxeles válidos promediados (mínimo: Banadir, ~330) |

Comunes: `district`, `month`, `source` (`own` / `parent:<distrito>` para Badhan y Dhahar), `available_from` (= mes + 2).
Los últimos meses de ERA5-Land pueden ser revisados por ECMWF; las climatologías se calculan en D3 solo con 1981–2017
(ERA5-Land) y 2000–2017 (NDVI).
