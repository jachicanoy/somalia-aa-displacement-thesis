# Diccionario — `data/processed/spike_thresholds.csv`

Umbral de pico por distrito (ADR-0003), calculado **solo** con meses observados de 2018–2023.

| Columna | Definición |
|---|---|
| `district` | Clave armonizada |
| `n_obs_dev` | Meses con `y` observado (no faltante) en 2018–2023 |
| `p90_dev` | Percentil 90 de `y` en esos meses; vacío si `n_obs_dev` < 48 |
| `rule` | `district_p90` o `pool_by_livelihood_zone_PENDING` (agrupación por zona de medios de vida pendiente) |
