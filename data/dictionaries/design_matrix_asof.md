# Diccionario — `data/processed/design_matrix_asof.csv`

Una fila por distrito × origen (inicio del mes t). Ver `docs/16_D3_MATRIZ_DISENO.md` para cortes y reglas.

| Columna | Definición |
|---|---|
| `district`, `origin` | Clave armonizada y origen (`YYYY-MM`) |
| `in_S2` | Distrito del conjunto principal S2 |
| `cut_<familia>` | Mes de corte usado por la familia (control de leakage) |
| `z_last` | log1p(y) último observado hasta el corte |
| `z_m3` | media de log1p(y), 3 meses hasta el corte |
| `z_m12` | ídem 12 meses |
| `z_dmean` | media histórica del distrito |
| `vol` | desviación típica de las diferencias de log1p(y), 13 meses |
| `med6` | mediana de y, 6 meses (evento de inicio de pico) |
| `seas_h1` | media estacional del mes objetivo para h=1 |
| `seas_h2` | ídem h=2 (principal) |
| `seas_h3` | ídem h=3 |
| `precip_s1` | lluvia acumulada 1 mes (mm) |
| `spi1` | SPI-1 |
| `precip_s3` | 3 meses |
| `spi3` | SPI-3 |
| `precip_s6` | 6 meses |
| `spi6` | SPI-6 |
| `nb_spi3` | SPI-3 medio de los vecinos |
| `ndvi_z1` | anomalía estandarizada de NDVI, 1 mes |
| `ndvi_z3` | ídem media de 3 meses |
| `nb_ndvi_z3` | ídem vecinos |
| `sm28_z3` | anomalía de humedad del suelo 0–28 cm, media de 3 meses |
| `sm100_z3` | ídem 0–100 cm |
| `tmax_z1` | anomalía de Tmax, 1 mes |
| `tmax_z3` | ídem 3 meses |
| `nb_sm28_z3` | ídem vecinos (0–28 cm) |
| `nb_tmax_z3` | ídem vecinos |
| `ev_s1` | eventos ACLED, 1 mes |
| `fat_s1` | víctimas mortales, 1 mes |
| `ev_s3` | 3 meses |
| `fat_s3` | 3 meses |
| `ev_s6` | 6 meses |
| `fat_s6` | 6 meses |
| `battles_s3` | batallas, 3 meses |
| `vac_s3` | violencia contra civiles, 3 meses |
| `explosions_s3` | explosiones, 3 meses |
| `nb_ev_s3` | eventos 3 meses, vecinos |
| `nb_fat_s3` | víctimas 3 meses, vecinos |
| `oni` | ONI de la estación que termina en el corte |
| `dmi` | DMI del mes de corte (ERSSTv5, cajas de Saji et al. 1999, anomalías frente a 1981–2017) |
| `price_imputed` | cereal imputado con la mediana regional |
| `cereal_z` | z del log del precio del cereal local |
| `water_z` | ídem agua |
| `goat_z` | ídem cabra |
| `wage_z` | ídem jornal |
| `tot_wage_cereal_z` | z del log de kg de cereal por jornal |
| `tot_goat_cereal_z` | z del log de kg de cereal por cabra |
| `cs_max_phase` | fase máxima FEWS NET, situación actual del último Outlook |
| `cs_share_p3` | proporción de zonas en fase 3+ |
| `ml1_max_phase` | fase máxima proyectada 0–3 meses |
| `ml1_share_p3` | ídem proporción 3+ |
| `ml2_max_phase` | fase máxima proyectada 4–7 meses |
| `ml2_share_p3` | ídem proporción 3+ |
| `fews_age` | meses desde el último Outlook |
| `log_pop` | log población 2017 |
| `log_density` | log densidad 2017 |
| `lhz_share_pastoral` | proporción de superficie pastoral |
| `lhz_share_agropastoral` | agropastoral |
| `lhz_share_riverine` | ribereña |
| `lhz_share_urban` | urbana |
