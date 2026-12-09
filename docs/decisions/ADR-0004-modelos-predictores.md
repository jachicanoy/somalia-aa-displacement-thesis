# ADR-0004 — Escalera de modelos, predictores y su disponibilidad temporal

**Estado:** Aceptada por el doctorando (2026-10-05). Pendiente del visto bueno de la dirección de tesis.
**Alcance:** núcleo predictivo de la tesis y P2. No aplica a P1.
**Depende de:** ADR-0001 (variable respuesta), ADR-0002 (regla de cero y distritos S2) y ADR-0003 (tarea, validación,
métricas, comparadores y referencias congeladas).

> Se decide **antes de construir cualquier predictor**. Ninguna variable explicativa se ha relacionado todavía con
> la variable respuesta (`06_PREREGISTRATION.md` §0).

## Contexto

- **Datos:** 52 distritos × 72 meses de desarrollo, unas 3.700 celdas, con fuerte dependencia temporal y espacial.
  Los picos se concentran en pocos episodios comunes (2018, 2020–2022). La muestra efectiva para aprender los picos
  es pequeña.
- **Listón (referencias congeladas):** la media del distrito (B2) y el modelo lineal con historial (B3). Ninguna
  anticipa picos; su decil PIT superior está entre 0,14 y 0,18.
- **Pregunta científica:** ¿la información de clima, conflicto y vulnerabilidad disponible en el origen mejora la
  predicción respecto a esas referencias? ¿Qué familia aporta?
- **Estado de los datos de predictores:**
  - Los CSV de CHIRPS en disco no son utilizables: umbrales calculados con 1995–2025 (look-ahead) y nivel admin1
    (auditoría, Paso 06).
  - ACLED está en disco, pero es una sola versión revisada (mediana de modificación: 1.199 días tras el evento)
    y termina el 2026-04-24.
  - FSNAU y SWALIM, pendientes de tu consulta interna en FAO.

## Decisión

### 1. Familias de predictores e inventario de disponibilidad

| Familia | Variable (distrito-mes) | Fuente | Latencia supuesta en el origen | Versiones archivadas | Riesgo | Estado |
|---|---|---|---|---|---|---|
| **F1 Clima observado** | Lluvia acumulada 1, 3 y 6 meses; anomalía estandarizada (SPI-1/3/6); días secos consecutivos | CHIRPS v2 mensual 0,05°, agregada a distrito (COD-AB) | Hasta t−1 (CHIRPS final ~3 semanas; preliminar en días) | El producto final se revisa poco; se usa el final | Bajo, si la climatología es previa | Por descargar |
| F1 | NDVI o anomalía de vegetación | MODIS/eVIIRS (USGS/FEWS NET) | Hasta t−1 | Sí | Bajo | Opcional |
| **F2 Clima pronosticado** | Probabilidad de terciles de lluvia de la temporada siguiente; índices ENSO e IOD | ICPAC/IRI (pronóstico archivado); NOAA CPC (ONI), BoM/NOAA (DMI) | Publicado antes de t | IRI sí; ICPAC [VERIFICAR] | Medio: hay que usar el pronóstico **emitido**, no el observado | Por evaluar |
| **F3 Conflicto** | Eventos y víctimas mortales por tipo (batallas, violencia contra civiles, explosiones), 1–3 meses; en el distrito y en distritos vecinos | ACLED | Hasta t−1, pero sin versión en tiempo real | No (una sola versión) | **Alto:** su contribución se reporta como cota optimista | En disco (hasta 2026-04) |
| **F4 Vulnerabilidad y seguridad alimentaria** | Fase IPC (proyectada y actual), precios de cereales, términos de intercambio, precio del agua, admisiones por desnutrición | IPC (HDX), FSNAU EW-EA, WFP VAM | Según la fecha de publicación de cada ronda | IPC sí (por análisis); FSNAU [VERIFICAR] | Medio: usar la fecha de **publicación**, no la de referencia | IPC disponible; FSNAU pendiente |
| F4 (estática) | Medio de vida dominante, población (WorldPop), distancia a centros urbanos | FSNAU, WorldPop | Estática | — | Bajo | Por descargar |
| **F5 Hidrología** (solo exploratoria) | Nivel de los ríos Juba y Shabelle respecto a los umbrales de AA | SWALIM | Días | [VERIFICAR] | Medio | Pendiente de SWALIM |

**Reglas comunes:**

1. **Corte de información.** Cada variable entra con el último dato **publicado** antes del origen, no con el último
   dato **de referencia**.
2. **Climatologías y umbrales solo con datos anteriores al desarrollo.** Para la lluvia se usa **1981–2017**: así
   ningún dato de 2018–2026 entra en la normalización. El resto de normalizaciones se calcula en cada origen solo
   con el pasado.
3. **Lista cerrada de transformaciones**, fijada aquí: medias o sumas en ventanas de 1, 3 y 6 meses; anomalías
   estandarizadas; valor del distrito y promedio de sus vecinos (contigüidad COD-AB). No se añaden otras
   transformaciones después de ver resultados.
4. **ACLED:** como no hay versión en tiempo real, todo modelo con F3 se compara con su versión sin F3. La diferencia
   se interpreta como cota superior del aporte del conflicto.
5. **Activaciones de AA** (oct-2023, abr-2024, oct-2024 y otras que se documenten): solo como anotación en V2, nunca
   como predictor.

### 2. Escalera de modelos

Todos los modelos usan **la misma capa de distribución** que las referencias (enmiendas 1 y 2 del ADR-0003): t de
Student sobre log1p(y), con escala por distrito y volatilidad, ajustada con residuos fuera de muestra. Así, cualquier
mejora frente a B2 o B3 viene de la información del predictor y no de una mejor calibración.

| Nivel | Modelo | Por qué |
|---|---|---|
| **M1** | Lineal sobre log1p(y): estructura de B3 + familias F1–F4 | Interpretable, pocos parámetros; prueba directa del aporte de cada familia |
| **M2** | Jerárquico (pooling parcial): pendientes de clima y conflicto que varían por zona de medio de vida, con previa reguladora | Permite que la sequía pese distinto en zonas pastorales que en ribereñas, sin sobreajustar por distrito |
| **M3** | Gradient boosting (LightGBM) sobre log1p(y), con la capa de escala común | Captura no linealidades e interacciones (sequía × conflicto) que sugiere la literatura sobre Somalia |

**Descartados como modelo principal:** deep learning, redes espacio-temporales y modelos de regímenes latentes. Con
unas 3.700 celdas dependientes y pocos episodios grandes no hay justificación (instrucciones del proyecto §4.3), y
absorberían lo que la tesis quiere atribuir a los predictores.

### 3. Selección en V1 y confirmación en V2

- **Ajuste de hiperparámetros:** solo dentro de V1, con origen móvil. Rejilla pequeña fijada de antemano: M2 con 2
  previas; M3 con 12 combinaciones como máximo de profundidad, tasa de aprendizaje y hojas mínimas.
- **Una sola especificación confirmatoria:** el modelo y el conjunto de familias con mejor métrica 1 en V1 (habilidad
  MAE-log frente a B3). Solo ese se evalúa como confirmatorio en V2, con la prueba jerárquica del ADR-0003. Evita
  comparaciones múltiples.
- **Ablación por familias** (sin F1, sin F2, sin F3, sin F4) y los demás niveles de la escalera: en V1 y en V2, como
  análisis secundario y descriptivo.
- **Interpretación:** la importancia de variables (SHAP en M3, coeficientes en M1 y M2) es importancia predictiva, no
  causalidad (instrucciones §13).

### 4. Secuencia de trabajo

1. Límites COD-AB admin2 de OCHA y tabla de equivalencias con las 76 claves del PRMN (también cierra el pendiente del
   ADR-0002).
2. CHIRPS mensual 1981–2026 agregado a distrito, con climatología 1981–2017 y SPI.
3. Variables de ACLED por distrito y mes, por tipo de evento, con vecinos.
4. IPC por distrito con fechas de publicación; índices ENSO e IOD.
5. FSNAU y SWALIM, cuando tengas respuesta de FAO.
6. Congelar el pre-registro (`status: FROZEN` y etiqueta git) **antes** de ajustar M1–M3 en V1.

## Consecuencias

- **El pre-registro se congela antes de ajustar modelos.** Las variables pueden construirse antes, pero no se
  relacionan con la variable respuesta hasta la congelación.
- **Si FSNAU no llega**, F4 queda reducida a IPC y precios WFP. Se declara como limitación, sin retrasar el resto.
- **Resultado nulo:** si ningún modelo supera a B2 y B3 en V2, ese es el resultado. Se reporta junto con la ablación
  y el análisis por régimen (inicios de pico frente a meses normales).

## Pendiente de verificar

- [ ] Disponibilidad de pronósticos estacionales ICPAC archivados con fecha de emisión.
- [ ] Fechas de publicación históricas de IPC y FSNAU.
- [ ] Si ACLED ofrece versiones históricas a usuarios académicos (permitiría medir el sesgo de revisión).
- [ ] Fuente oficial de zonas de medios de vida (FSNAU) para M2.

## Nota de implementación 1 (2026-10-05)

- **Geometría.** OCHA COD-AB admin2 v03 (válida desde 2025-01-08; CC BY-IGO; `data/raw/COD_AB/`). Las 91 unidades
  pasan a las **76 claves del PRMN**: los 18 subdistritos de Banadir se disuelven en `banadir`. Badhan y Dhahar no
  tienen polígono propio en COD-AB y heredan el clima y el conflicto del distrito que contiene su localidad
  (coordenadas aproximadas: Badhan → Ceerigaabo, Dhahar → Laasqoray). **[VERIFICAR coordenadas y distritos padre]**
- **CHIRPS.** v2.0 mensual de África, 1981-01 → 2026-08, promedio de píxeles por distrito
  (`scripts/predictors/build_chirps_district.py` → `data/interim/predictors/chirps_district_month.csv`, sha256
  13cd8bb4…b372; de 10 a 865 píxeles por distrito).
- **Corrección de latencia.** La fecha de publicación de los archivos finales recientes es de **9 a 26 días después
  de fin de mes**. En el origen (primer día del mes t), el mes t−1 aún no está publicado, así que **CHIRPS entra
  hasta t−2**, no hasta t−1 como decía la tabla. Además, 396 de 548 archivos fueron reprocesados más de un año
  después: los valores históricos son la versión actual, no la que existía en tiempo real (revisión menor; se
  declara).
- **ACLED.** `scripts/predictors/build_acled_district.py` → `acled_district_month.csv`, 2015-01 → 2026-03 (abril
  de 2026 está incompleto y se excluye). Ceros explícitos para todos los distritos (cobertura nacional). **ACLED no
  cubre V2 desde 2026-04 ni V3:** hace falta una nueva extracción antes de evaluar.

## Enmienda 1 (2026-10-12) — conjunto climático alineado con los triggers oficiales

**Motivo.** La lluvia sola no representa la sequía agropastoral de Somalia. El marco nacional de sequía usa SPI-3,
zVCI-3 y humedad del suelo z-3, y el CDI de SWALIM combina lluvia, temperatura y NDVI (`12_MARCO_AA_SOMALIA.md`).
La decisión se toma antes de relacionar cualquier predictor con la variable respuesta.

**Familia F1 (clima observado) ampliada:**

| Indicador | Fuente preferida | Climatología (fija) | Latencia en el origen |
|---|---|---|---|
| SPI-1/3/6 | CHIRPS v2.0 (construido) | 1981–2017 | t−2 (medida: 9–26 días tras fin de mes) |
| Anomalía de vegetación (NDVI estandarizado / VCI) | MODIS MOD13A3 o eVIIRS | 2000–2017 | t−1 [VERIFICAR] |
| Anomalía de humedad del suelo (z, 0–28 cm y 0–100 cm) | ERA5-Land | 1981–2017 | t−1 (≈5 días) [VERIFICAR] |
| Anomalía de temperatura máxima | ERA5-Land o CHIRTS-ERA5 | 1981–2017 | t−1 [VERIFICAR] |

**F2:** índices ENSO (ONI, NOAA CPC) e IOD (DMI, NOAA PSL), con la última publicación disponible en el origen.

**Reglas añadidas:**
1. **Un indicador por proceso en M1** (lluvia, vegetación, calor; humedad del suelo solo si sustituye a la
   vegetación), para limitar la colinealidad. M3 puede usar todos.
2. **El aporte del clima se evalúa como bloque** (ablación de F1 completa), no variable por variable.
3. **CDI de SWALIM:** se añadirá como indicador operativo si llega, pero no sustituye al bloque.
4. **La lista cerrada de transformaciones no cambia:** solo se añaden fuentes.

## Nota de implementación 2 (2026-12-08) — familia F4 (vulnerabilidad)

No modifica la decisión: concreta la vía de acceso a las fuentes ya previstas (IPC, FSNAU, WFP). Decisiones del
doctorando tomadas antes de relacionar ningún predictor con la variable respuesta:

- **Precios WFP (HDX) descartados.** La ficha de HDX indica una actualización de 2026-11-22, pero los datos terminan en
  2021-11 (25 mercados). No cubren V2. Se conservan en `data/raw/WFP_PRICES/` como evidencia.
- **Precios FSNAU vía FEWS NET Data Warehouse** (API pública, sin credenciales; `data/raw/FEWSNET/`): 39 mercados en 38
  distritos, 2002 → 2026-10. Artículos fijos: arroz, agua, cabra, jornal y el cereal local de cada mercado (el de más
  observaciones en 2016–2023 entre sorgo rojo, maíz blanco y sorgo blanco; fijado a priori). Términos de intercambio en
  moneda local: kg de cereal por jornal y por cabra.
- **A1. Inseguridad alimentaria = clasificación compatible con IPC de FEWS NET**, una sola serie 2016-10 → 2026-10
  (29 Outlooks: feb, jun y oct). Solo los Outlooks: las actualizaciones mensuales existen desde 2019 y cambiarían la
  cadencia dentro del desarrollo. Indicadores por distrito: fase máxima y proporción de unidades zona×distrito en fase
  3+, para situación actual (CS) y proyecciones ML1 y ML2 (proporción no ponderada: no hay áreas ni población por
  unidad). Faltan los Outlooks de feb y jun de 2025 (interrupción de FEWS NET), dentro de V2. El IPC oficial (HDX, desde
  2021-01) queda solo para sensibilidad en V2. Cambios de protocolo dentro de la serie: IPC 2.0 → 3.0 (2019) → 3.1
  (2022).
- **B1. Distritos sin mercado:** mediana de los mercados de su región (admin1 de COD-AB), artículo por artículo, con
  bandera `imp_<variable>`. En 2018–2023, entre el 53 % y el 71 % de los valores distrito-mes son regionales: **la señal
  de precios es esencialmente regional** (limitación declarada).
- **C. Disponibilidad:** un Outlook o un precio del mes R se usa desde el origen R + 2. Evidencia de publicación: el
  Outlook de jun-2019 se emitió el 2019-07-01 (FSNAU); el de feb-2024 se anunció para principios de marzo (Key Message
  Update de ene-2024). Precios FSNAU: R + 2, igual que la variable respuesta [VERIFICAR con fechas de los Market Updates].
- **Mapa de distritos de FEWS NET (74):** su Badhan cubre el antiguo Laasqoray y no existe Dhahar; Laasqoray y Dhahar
  toman el valor de Badhan (columna `source`).

Código: `src/somdisp/fewsnet.py`, `scripts/pipeline/d2_build_f4.py`; pruebas en `tests/test_fewsnet.py`.
Salidas: `data/interim/predictors/fewsnet_classification_district_report.csv` (sha256 31a10f5e…912d) y
`fsnau_prices_district_month.csv` (sha256 1dabf4a0…51a3).

## Nota de implementación 3 (2026-12-08) — CHIRPS actualizado y covariables estáticas

- **CHIRPS** migrado a `somdisp.chirps` (ruta nueva del CHC). Regresión exacta (diferencia 0, mismos píxeles) en 2018-01 y
  2026-08; añadidos 2026-09 y 2026-10 (publicados el 15-oct y el 13-nov: latencia t−2 confirmada).
- **Población:** WorldPop 2017 (último año anterior al desarrollo), suma por distrito. Total 14,4 M.
- **Zonas de medios de vida:** FEWS NET SO_LHZ_2015; sistema de vida fijado por nombre de zona (el campo `zone_type` de la
  API es incoherente y no se usa). Zona dominante por superficie: 54 distritos pastorales, 19 agropastorales, 2
  ribereños, 1 urbano (Banadir). Esta tabla permite aplicar la agrupación por zona de los umbrales de pico prevista en
  el ADR-0003 para distritos con < 48 meses observados (todos fuera de S2); no se aplica sin decisión del doctorando.

## Nota de implementación 4 (2026-12-09) — ERA5-Land, NDVI, ACLED y PSMN nuevos

- **ERA5-Land y NDVI** (descarga del doctorando vía GEE): rejilla completa 76 distritos, sin nulos; ERA5-Land 1981-01 →
  2026-11, NDVI 2000-02 → 2026-11. Humedad del suelo ponderada por espesor (0–28 y 0–100 cm, como pide la enmienda 1).
  Disponibilidad: mes + 2 (el 2026-12-09 ya estaba noviembre en ambas colecciones).
- **ACLED: error de duplicación corregido.** La extracción de abril repite la mayoría de las filas de Somalia (75.445
  filas, 39.583 eventos únicos) y la tabla de octubre contaba eventos y víctimas casi dos veces (74.699 eventos frente a
  39.172). Ningún modelo la había usado. `somdisp.acled` elimina duplicados por `event_id_cnty` (prueba incluida) y la
  tabla se reconstruye con la **extracción del 2026-12-09** (2015-01 → 2026-11), que cubre V2 y el inicio de V3.
  Revisión abril→diciembre en 2015-01 → 2026-03: 18 eventos eliminados, 8 añadidos, 3 cambios de víctimas, 17 de tipo y
  **79 de distrito** (`outputs/d2_acled/revision_apr_vs_dec.csv`).
- **PSMN (exportación del 2026-12-09):** 2016-01 → 2026-10, mismas columnas. Frente a la congelada solo cambian 3 meses
  (2025-11 +0,16 %, 2026-05 +0,94 %, 2026-08 +1,00 %): revisiones pequeñas y recientes. El último mes disponible el
  2026-12-09 era octubre, coherente con L = 2. La exportación congelada de octubre sigue siendo la de V2; la nueva se guarda
  como versión para V3 (`outputs/d2_psmn/`).

## Nota de implementación 5 (2026-12-09) — matriz de diseño (D3)

Implementada en `src/somdisp/features.py` según la lista cerrada de transformaciones; detalle, cortes por familia y
controles de leakage en `docs/16_D3_MATRIZ_DISENO.md`. Cortes añadidos a `config.yaml` (`feature_lags`): historia y clima
t−2, ACLED t−1, ONI t−2, DMI t−3. Omisión declarada: días secos consecutivos (requieren lluvia diaria). DMI: la fuente
HadISST de NOAA PSL está detenida en mayo de 2026; hay que sustituirla antes de V3.

## Nota de implementación 6 (2026-12-09) — fuente del DMI

La serie DMI de NOAA PSL (HadISST1.1) dejó de actualizarse en mayo de 2026. A petición del doctorando, ENSO e IOD se
actualizan antes de seguir: ONI hasta SON-2026 (CPC, publicado el 2026-12-03) y DMI recalculado en su totalidad con
NOAA ERSSTv5 (definición de Saji et al., 1999; anomalías frente a 1981–2017), sin empalmar fuentes. Corte en el origen:
t−2 (antes t−3). r = 0,82 con la serie anterior en 1981–2026-05.
