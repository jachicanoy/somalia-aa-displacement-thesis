# 16 — D3: matriz de diseño "as-of" (2026-12-09)

**Objetivo que sirve:** O2 (predictores sin leakage). **Fase:** desarrollo, antes del pre-registro (D4).
**Regla:** la matriz contiene solo predictores. No incluye la variable objetivo ni se ha relacionado ningún predictor
con el desplazamiento; eso ocurre en D5, tras congelar el pre-registro.

## 1. Producto

`data/processed/design_matrix_asof.csv`: 8.208 filas (76 distritos × 108 orígenes, 2018-01 → 2026-12), 58 predictores,
columnas `cut_<familia>` con el mes de corte usado y la bandera `in_S2`. Código: `src/somdisp/features.py`,
`scripts/pipeline/d3_build_design_matrix.py`. Diccionario: `data/dictionaries/design_matrix_asof.md`.

## 2. Corte de información por familia (`config.yaml: feature_lags`)

| Familia | Corte en el origen t | Base |
|---|---|---|
| Historia del desplazamiento | t−2 | Medida (exportaciones del 2026-10-03 y 2026-12-09) |
| CHIRPS, ERA5-Land, NDVI | t−2 | Fechas de publicación medidas |
| ACLED | t−1 | ADR-0003 §1 (versión única revisada: cota optimista) |
| ONI | t−2 | SON-2026 publicado el 2026-12-03 |
| DMI | t−2 | Calculado con ERSSTv5 (nov-2026 publicado el 2026-12-03) |
| Precios FSNAU | mes del precio + 2 | Decisión C |
| FEWS NET | último Outlook con mes del informe + 2 ≤ t | Decisión C |

## 3. Decisiones de construcción (dentro de la lista cerrada del ADR-0004; revisables antes de D4)

1. **SPI** por el método de McKee: gamma ajustada por distrito y mes calendario sobre 1981–2017, con masa en cero.
2. **Anomalías** (NDVI, humedad del suelo, Tmax): z por distrito y mes calendario con climatología fija (1981–2017;
   NDVI 2000–2017). Ventanas: NDVI y Tmax 1 y 3 meses; humedad del suelo 3 meses (0–28 y 0–100 cm).
3. **Vecinos** (contigüidad *queen* de COD-AB): solo para SPI-3, NDVI z3, humedad 0–28 z3, Tmax z3, eventos y víctimas
   de ACLED a 3 meses. Badhan y Dhahar toman los vecinos de su padre.
4. **Precios:** z del logaritmo frente a la propia historia del distrito hasta el mes del precio (ventana creciente,
   mínimo 24 meses), más la bandera de imputación regional del cereal.
5. **Historia del desplazamiento:** mismas definiciones que B3 (`baselines_v1.Feats`); para S2 se calculan con el
   universo S2 (idénticas a las referencias congeladas, prueba incluida) y para los demás distritos con los 76.
6. **Omisión declarada:** los días secos consecutivos del ADR-0004 no se construyen (requieren lluvia diaria).

## 4. Controles de leakage

- **Corte por familia:** 0 violaciones en las 9 familias (`outputs/d3/leakage_check.csv`).
- **Invariancia por truncamiento** (`tests/test_features.py`): para un origen de desarrollo (2021-06) y otro de V2
  (2025-03), la fila es idéntica si se eliminan todos los datos posteriores al origen.
- **Concordancia con las referencias:** las variables de historia coinciden con las de B0–B3 congeladas.

## 5. Observaciones descriptivas (solo predictores)

- 2022 aparece con SPI-3 y humedad del suelo negativos (sequía); 2020, húmedo.
- La antigüedad del último Outlook FEWS NET sube a 7,5 meses en 2025 (faltan los de feb y jun de 2025).
- La anomalía de Tmax tiene media +0,9 respecto a 1981–2017 (tendencia de calentamiento): en los modelos actuará en
  parte como tendencia temporal. A tener en cuenta en la interpretación.
- El SPI se acota en ±4,75 (probabilidades extremas recortadas a 10⁻⁶).

## 6. Pendientes

- **DMI (resuelto el 2026-12-09):** la serie HadISST de NOAA PSL está detenida en mayo de 2026. Se recalcula **toda** la
  serie con ERSSTv5 de NOAA (cajas de Saji et al., 1999; anomalías frente a 1981–2017; `somdisp.climate_indices`), sin
  empalmar fuentes. Concordancia con HadISST en 1981–2026-05: r = 0,82 (0,88 desde 2018); la desviación típica es algo
  mayor (0,44 frente a 0,34). Último dato: nov-2026 (dipolo positivo, +0,66). ONI actualizado hasta SON-2026.
- Los resúmenes de cobertura están en `outputs/d3/coverage.csv`.
