# Diccionario — `data/interim/predictors/chirps_district_month.csv`

Familia F1 (clima observado, ADR-0004). CHIRPS v2.0 mensual (África, 0,05°), media de píxeles cuyo centro cae en el
distrito (COD-AB v03; Banadir disuelto en una unidad). 1981-01 → 2026-10. Generado por
`scripts/predictors/build_chirps_district.py` (oct-2026) y actualizado con `somdisp.chirps` / `scripts/pipeline/d2_update_chirps.py`
(2026-12-08; regresión exacta en 2018-01 y 2026-08).

| Columna | Definición |
|---|---|
| `district`, `month` | Clave armonizada y mes |
| `precip_mm` | Precipitación mensual media del distrito (mm) |
| `n_pixels` | Píxeles promediados (Badhan/Dhahar: los de su padre) |

Fecha de publicación de cada archivo en `chirps_file_metadata.csv` (cabecera `Last-Modified`). El servidor del CHC movió CHIRPS v2.0 a `/products/CHIRPS/v2.0/` (actualizado en `somdisp.chirps`). Publicación medida:
sep-2026 el 15-oct, oct-2026 el 13-nov (t−2 en el origen).
