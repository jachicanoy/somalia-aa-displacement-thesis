---
status: READY_FOR_FREEZE
version: 0.9
prepared_on: 2026-12-09
frozen_on: null
frozen_commit: null
freeze_plan: congelar tras la reunión con la dirección del 2026-12-10 (status FROZEN, fecha, commit y tag git `prereg-frozen-AAAA-MM-DD`)
---

# 06 — Pre-registro de la evaluación predictiva

> Documento completo y listo para congelar. Se congela **antes** de ajustar cualquier modelo M1–M3 y antes de
> relacionar cualquier predictor con la variable respuesta. Todo cambio posterior a la congelación se registra en §13
> como desviación fechada y motivada. Fuentes: ADR-0001 a ADR-0004 (con sus enmiendas y notas de implementación),
> `config/config.yaml`, `docs/16_D3_MATRIZ_DISENO.md`.

## 0. Qué se ha visto antes de congelar

- **Datos inspeccionados de forma descriptiva:** estructura, cobertura, totales, revisiones y latencias de todas las
  fuentes (auditoría del 2026-10-03, PSMN, ACLED, FEWS NET, precios, clima).
- **Modelos ajustados:** solo las referencias B0–B3, únicamente en V1 (objetivos ≤ 2023-12), congeladas el 2026-10-05
  (tag `baselines-frozen-2026-10-05`).
- **Predictores construidos** (D2–D3, `data/processed/design_matrix_asof.csv`) y descritos solo marginalmente
  (distribuciones por año). **No** se ha calculado ninguna asociación, correlación, gráfico conjunto ni modelo entre un
  predictor y la variable respuesta, en ningún periodo.
- **V2 (2024–2026):** inspeccionado solo en cobertura y totales de la variable respuesta. Por eso V2 no es "no visto"
  en sentido estricto; V3 sí lo es.

## 1. Pregunta, hipótesis y unidad

- **Pregunta:** ¿la información de clima, conflicto y vulnerabilidad disponible al inicio de cada mes mejora el pronóstico
  del desplazamiento reportado por distrito de origen frente a una referencia que solo usa la historia del
  desplazamiento?
- **H1 (principal):** el modelo confirmatorio supera a B3 en MAE-log1p a h = 2 en V2.
- **H2 (orientada a la decisión, solo si H1 se cumple):** el modelo confirmatorio supera a B2 en el Brier del evento pico.
- **Unidad:** distrito de origen × mes. **Conjunto principal:** S2 (52 distritos, `config/district_set_S2.csv`, sha256
  en `config.yaml`), regla de cero por exposición de detección E ≥ 0,8 (ADR-0002).

## 2. Variable respuesta, eventos y horizontes

- **y:** individuos desplazados por distrito de origen y mes (PSMN de ACNUR). Celdas faltantes según ADR-0002: se
  excluyen del entrenamiento y de la evaluación.
- **Escala de modelado:** z = log1p(y).
- **Evento pico (métrica 2):** y > p90 del distrito en 2018–2023 (congelado en `data/processed/spike_thresholds.csv`).
- **Evento inicio de pico (secundario):** y > max(5 × mediana de los 6 meses hasta el corte, 100).
- **Origen:** primer día del mes t. **Horizonte principal:** h = 2 (objetivo t+1). Secundarios h = 1 y 3; exploratorios 4–6.

## 3. Conjuntos de evaluación

| Etapa | Orígenes | Objetivos | Fuente del PSMN | Papel |
|---|---|---|---|---|
| V1 | 2020-01 → 2023-12, móvil con ventana creciente desde 2018-01 | ≤ 2023-12 | Exportación congelada (2026-10-03) | Selección de modelo, familias e hiperparámetros |
| V2 | 2024-01 → 2026-08 | ≤ 2026-08 | Exportación congelada (2026-10-03) | **Confirmatoria**, una sola vez, con la especificación elegida en V1 |
| V3 | desde 2026-09 | objetivos con ≥ 12 meses evaluables | Exportación mensual archivada; el objetivo m se puntúa con la primera exportación descargada ≥ 2 meses después de m | Replicación prospectiva |

En cada origen se reentrena solo con los objetivos observables en ese origen (m ≤ t − 2) y con los predictores de su
propio corte. Primer objetivo de entrenamiento: 2019-01 (12 meses de historia), igual que en las referencias.

## 4. Predictores (lista cerrada)

Construidos en D3 (`src/somdisp/features.py`). Cortes en el origen t (`config.yaml: feature_lags`): historia y clima t−2;
ACLED t−1; ONI y DMI t−2; precios FSNAU y Outlook FEWS NET con su mes + 2.

| Familia | Variables |
|---|---|
| Historia (estructura B3) | z_last, z_m3, z_m12, z_dmean, vol, seas_h{h}, mes calendario, distrito |
| F1 clima observado | precip_s1/s3/s6, spi1/3/6, nb_spi3, ndvi_z1/z3, nb_ndvi_z3, sm28_z3, sm100_z3, nb_sm28_z3, tmax_z1/z3, nb_tmax_z3 |
| F2 índices | oni, dmi |
| F3 conflicto | ev_s1/s3/s6, fat_s1/s3/s6, battles_s3, vac_s3, explosions_s3, nb_ev_s3, nb_fat_s3 |
| F4 vulnerabilidad | cs/ml1/ml2 max_phase y share_p3, fews_age; cereal_z, water_z, goat_z, wage_z, tot_wage_cereal_z, tot_goat_cereal_z, price_imputed; log_pop, log_density, lhz_share_* |

**Decisiones de construcción fijadas en este pre-registro** (revisadas el 2026-12-09; ver `docs/16` §3):

1. **SPI por el método de McKee** (gamma con masa en cero, climatología 1981–2017). Es el estándar que usan los
   disparadores oficiales de sequía en Somalia (SPI-3); un z-score simple de la lluvia sesgaría las colas en zonas áridas.
2. **Media de vecinos solo para seis variables** (SPI-3, NDVI z3, humedad 0–28 z3, Tmax z3, eventos y víctimas a 3
   meses). Con ~3.700 celdas dependientes, añadir vecinos a todas las variables duplicaría la dimensión sin hipótesis
   que lo justifique. Las seis cubren un indicador por proceso más el conflicto, que es donde la literatura sobre Somalia
   documenta efectos de contagio entre distritos.
3. **Precios estandarizados con la propia historia del distrito** (ventana creciente hasta el mes del precio, ≥ 24
   meses). Una climatología fija no es posible (la serie empieza en 2016) y la ventana creciente no usa información futura.
4. **Días secos consecutivos: omisión declarada.** Requieren lluvia diaria; el SPI-1 y la lluvia de 1 mes cubren la
   señal de corto plazo. Se reporta como limitación.

## 5. Modelos

Todos los modelos producen una distribución predictiva con **la misma capa que las referencias**: t de Student sobre z,
escala por distrito y log de la volatilidad de 12 meses, calibrada con residuos fuera de muestra (ADR-0003, enmiendas 1 y 2).

- **B0–B3:** congeladas (ADR-0003). Comparadores: B3 para MAE-log1p; B2 para el Brier del pico.
- **M1 (lineal):** mínimos cuadrados sobre z con la estructura de B3 (efectos de distrito y de mes calendario, z_last,
  z_m3, z_m12) más un indicador por proceso (enmienda 1 del ADR-0004): spi3, ndvi_z3, tmax_z3, nb_spi3 (F1); oni, dmi
  (F2); log1p(ev_s3), log1p(fat_s3), log1p(nb_ev_s3) (F3); cs_share_p3, ml1_share_p3, cereal_z, water_z,
  tot_goat_cereal_z (F4). Las variables estáticas no entran (colineales con el efecto de distrito).
- **M2 (jerárquico):** M1 con pendientes de F1 y F3 que varían por sistema de vida dominante (pastoral, agropastoral,
  ribereño, urbano): pendiente global + desviación por grupo con previa normal N(0, τ²), estimada por máximo a
  posteriori. Rejilla: τ ∈ {0,1; 0,5}.
- **M3 (LightGBM):** objetivo z, todas las variables de §4 (sin identificador de distrito; con estáticas y mes
  calendario), 300 árboles, sin parada temprana. Rejilla (12): profundidad máxima {3, 5} × tasa de aprendizaje {0,03; 0,1}
  × mínimo de observaciones por hoja {20, 50, 100}. Semilla: `config.yaml: project.seed`.
- **Faltantes:** M1 y M2 imputan con la mediana de la ventana de entrenamiento y añaden una indicadora de faltante para
  precios y FEWS NET; M3 usa el tratamiento nativo de LightGBM.

## 6. Selección en V1 (una sola especificación confirmatoria)

Candidatos: M1, M2 (2 valores de τ) y M3 (12 combinaciones), cada uno con el conjunto completo de familias F1–F4 y con
las cuatro ablaciones (sin F1, sin F2, sin F3, sin F4). Se elige **la combinación modelo × familias × hiperparámetros
con mayor habilidad MAE-log1p frente a B3 en V1 (h = 2)**. Si la diferencia con un candidato más simple no es
distinguible (IC95 bootstrap de la diferencia contiene 0), se elige el más simple en el orden M1 < M2 < M3 y, dentro de
cada uno, el que tenga menos familias. Solo esa especificación se evalúa como confirmatoria en V2.

## 7. Métricas y criterio de éxito

- **Prueba jerárquica en V2, h = 2, S2:** (1) habilidad 1 − MAE_modelo / MAE_B3 en log1p > 0 con el IC95 por encima de 0;
  (2) solo si (1) se cumple, Brier skill score del evento pico frente a B2 > 0 con el mismo criterio.
- **Secundarias:** CRPS en log, CRPS ponderado por encima de log1p(p90), cobertura del 80 %, PIT, Brier del inicio de
  pico, AUC-PR, tasa de aciertos y falsas alarmas; por régimen (inicio de pico / flujo de fondo), por año, por nivel de
  exposición de detección y en h = 1 y 3.
- **Incertidumbre:** bootstrap de bloques sobre distritos y meses, B = 1.000, semilla `config.yaml: project.seed`.

## 8. Análisis secundarios y de sensibilidad (descriptivos, no confirmatorios)

1. Ablación por familias en V2 (la especificación elegida sin F1, F2, F3, F4). **F3 se interpreta como cota optimista**
   (ACLED versión única revisada).
2. Latencia L = 3 para la variable respuesta.
3. Umbral de exposición 0,6 y 0,9; conjuntos S1 (76 distritos con máscara) y S3 (32 estables en desarrollo y prueba).
4. IPC oficial (HDX, desde 2021) en lugar de FEWS NET en V2.
5. Padre alternativo para Badhan (Laasqoray en lugar de Ceerigaabo).
6. Activaciones de acción anticipatoria (oct-2023, abr-2024, oct-2024 y las que se documenten) como anotación en V2.

## 9. Interpretación (importancia predictiva, no causal)

Coeficientes de M1/M2 y SHAP de M3 se interpretan como importancia predictiva bajo el esquema de validación usado,
nunca como efecto causal.

## 10. Interpretaciones pre-declaradas

| Resultado en V2 | Interpretación |
|---|---|
| (1) y (2) positivas | La información de clima, conflicto y vulnerabilidad añade capacidad predictiva a un mes vista sobre la historia del desplazamiento, también para anticipar picos. Utilidad operacional a evaluar con umbrales y costes (O6). |
| (1) positiva, (2) no | Mejora el nivel medio pero no la anticipación de picos: utilidad limitada para disparadores de acción anticipatoria. |
| (1) nula o negativa | Con la información disponible en tiempo real y este instrumento de medición, los predictores no mejoran a una referencia basada en la historia. Se reporta como resultado, con la ablación y el análisis por régimen; no se reajusta la especificación. |
| V2 y V3 discrepan | V3 tiene poca potencia (12 meses): se reporta la discrepancia y su posible relación con el régimen (El Niño 2026). |

## 11. Reproducibilidad

Código en `src/somdisp` (32 pruebas), datos originales con hash en `data/MANIFEST.sha256`, configuración en
`config/config.yaml`, entorno en `environment.yml`, semilla global `project.seed`. Las referencias B0–B3 se mantienen
con su semilla congelada (20261005).

## 12. Congelación

Al congelar: `status: FROZEN`, `frozen_on`, `frozen_commit` y tag `prereg-frozen-AAAA-MM-DD`. Desde ese momento se
ajustan los modelos en V1 (D5) y, tras elegir la especificación, se evalúa V2 una sola vez.

## 13. Registro de desviaciones

(vacío)
