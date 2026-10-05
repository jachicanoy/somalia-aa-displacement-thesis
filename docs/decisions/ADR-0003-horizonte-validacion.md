# ADR-0003 — Momento de predicción, información disponible, horizontes, validación, referencias y métrica

**Estado:** Aceptada por el doctorando con cuatro ajustes (2026-10-05). Pendiente del visto bueno de la dirección de tesis.
**Alcance:** núcleo predictivo de la **tesis** (capítulos de modelado) y del futuro artículo predictivo (P2). **No aplica a P1**, que es descriptivo y de medición.
**Depende de:** ADR-0001 (variable respuesta) y ADR-0002 (regla de cero o faltante y conjunto S2).

> Se decide **antes de construir predictores y de ajustar cualquier modelo**. No se ha calculado ninguna métrica
> de desempeño. Cuando se acepte, sus elementos pasan a `docs/06_PREREGISTRATION.md` (§1, §3 y §5) y a
> `config/config.yaml`.

## Contexto

La tarea predictiva tiene que responder: *qué se predice, con qué información, desde qué momento y para qué
horizonte*. Faltan cuatro elementos:

1. **Latencia de publicación del PRMN/PSMN.**
   - La exportación del 2026-10-03 contiene datos hasta la semana `202635` (fin de agosto de 2026) y ningún dato de
     septiembre. A primeros del mes t, el último mes publicado era t−2.
   - La evaluación de NRC (2021) indica 1–2 meses de demora en el análisis.
   - **Limitación:** es una sola fotografía; no hay serie de versiones para medir la latencia ni la revisión de los
     meses recientes. La revisión conocida (HDX frente a PSMN) solo cubre años completos: 2016 baja un 26 %, y
     desde 2017 las diferencias son ≤ 2 %.
2. **Marcos de acción anticipatoria en Somalia** (`docs/12_MARCO_AA_SOMALIA.md`):
   - Sequía: activación 1–3 meses antes del pico y preparación 3–6 meses antes.
   - Inundación ribereña: de 1 semana a 1 mes.
3. **El periodo 2024–2026 ya se ha inspeccionado** de forma descriptiva (cobertura y totales), sin relacionarlo
   con predictores (`06_PREREGISTRATION.md` §0). Por tanto no es "no visto" en sentido estricto.
4. **Distribución muy asimétrica** (mediana 200; p99 ≈ 30.000 por distrito-mes), con ceros definidos por el
   ADR-0002.

## Decisión

### 1. Momento de predicción y corte de información

- **Origen de predicción:** el primer día del mes t.
- **Variable respuesta disponible:** solo hasta el mes **t−2** (latencia L = 2). Como sensibilidad, L = 3, por si
  hay meses recientes incompletos.
- **Predictores:** cada fuente lleva su propia latencia documentada. Solo se usa lo que estaría publicado en el
  origen.
  - Clima (CHIRPS): hasta t−1.
  - ACLED: hasta t−1, pero con la advertencia de que la versión es única y revisada (ver más abajo).
  - FSNAU, IPC y precios: según su fecha de publicación.
- **Transformaciones:** percentiles climáticos, normalizaciones, umbrales y pesos se calculan solo con datos
  anteriores al origen (o solo con 2018–2023 cuando se congelan). Esto corrige el riesgo de usar los percentiles de
  CHIRPS calculados con 1995–2025.
- **ACLED:** solo hay una versión, en la que el 88,5 % de los eventos se modificó más de 30 días después.
  - No se puede reconstruir lo que se sabía en tiempo real, así que su contribución se reporta como **cota
    optimista**.
  - Se incluye un modelo sin ACLED como contraste.

### 2. Horizontes

- **Principal (único confirmatorio):** h = 2, el mes t+1 desde un origen a inicio del mes t. Da un mes de antelación,
  coherente con la activación ante sequía (1–3 meses antes del pico).
- **Secundarios:** h = 1 (casi nowcast: el mes en curso, sin margen de acción) y h = 3.
- **Exploratorios:** h = 4–6 (ventana de preparación).
- Un solo horizonte principal evita comparaciones múltiples en el análisis confirmatorio.

### 3. Variable objetivo

- **Principal:** conteo total de individuos desplazados por distrito de origen y mes. Las celdas faltantes según
  el ADR-0002 se excluyen.
- **Secundario (orientado a la acción anticipatoria):**
  - Evento "pico": el conteo supera el percentil 90 del propio distrito, calculado con 2018–2023 y congelado.
    Solo si el distrito tiene ≥ 48 meses observados en 2018–2023; si no, umbral agrupado por zona de medios de
    vida (calculado también con 2018–2023). [VERIFICAR fuente de zonas de medios de vida: FSNAU]
  - Desagregación por motivo (sequía, conflicto, inundación), solo descriptiva y exploratoria.

### 4. Validación

| Etapa | Datos | Uso |
|---|---|---|
| **V1, desarrollo** | Origen móvil con ventana creciente: entrenamiento desde 2018-01, orígenes mensuales de 2020-01 a 2023-12 | Elegir la especificación y los hiperparámetros. Sin K-fold aleatorio. Respeta L = 2 en cada origen. |
| **V2, prueba fuera de tiempo (confirmatoria principal)** | Orígenes de 2024-01 a 2026-08 | Una sola evaluación con la especificación congelada tras V1. Se reentrena en cada origen solo con lo disponible. Se reporta estratificada por exposición de detección (ADR-0002). Se declara que el periodo se inspeccionó antes de forma descriptiva, sin relacionarlo con predictores. |
| **V3, prueba prospectiva (replicación)** | Meses publicados tras congelar el pre-registro (de 2026-09 en adelante; mínimo 12 meses) | Replicación preregistrada y evidencia operacional. No es la prueba principal porque 12 meses pueden no contener eventos extremos (poca potencia). Requiere archivar cada mes la exportación del PSMN. |

- **Incertidumbre:** intervalos por bootstrap de bloques. Se remuestrean distritos y bloques de meses, para
  respetar la dependencia espacial y temporal.
- **Extremos:** los resultados se reportan por separado para los meses en el p90 del distrito.

### 5. Referencias (fijadas antes de ajustar modelos)

| Código | Referencia |
|---|---|
| B0 | Persistencia: el último valor observado del distrito (t−2) |
| B1 | Media estacional del distrito: mismo mes calendario, años disponibles antes del origen |
| B2 | Media histórica del distrito antes del origen |
| B3 | Binomial negativa solo con rezagos de la variable respuesta (≥ t−2), estacionalidad y efecto de distrito |

- La pregunta principal es si los predictores de clima, conflicto y vulnerabilidad mejoran **sobre B3**.
- B0–B2 muestran si B3 aporta algo sobre referencias ingenuas.

### 6. Métricas

**Prueba jerárquica, en este orden (solo se pasa a la 2 si la 1 es positiva):**

1. **Principal 1:** MAE en escala log1p en h = 2, como habilidad frente a B3: 1 − MAE_modelo / MAE_B3.
2. **Principal 2 (orientada a la decisión):** Brier skill score del evento "pico" en h = 2, frente a B3.

- **Requisito:** todos los modelos candidatos deben producir una **distribución predictiva** (no solo un valor),
  de la que se derivan la probabilidad de pico y el CRPS.
- **Secundarias:** CRPS y cobertura de intervalos; devianza de Poisson y binomial negativa; AUC-PR, tasa de aciertos
  y de falsas alarmas del pico; sesgo agregado (cociente de totales); todo ello también en h = 1 y h = 3.
- **Criterio de mejora:** habilidad > 0 con el intervalo bootstrap del 95 % por encima de 0 en V2. V3 se reporta
  como replicación.
- Un resultado nulo o negativo se reporta como resultado.

## Consecuencias

- **Lo que hay que construir:**
  - el panel de la variable respuesta con la máscara del ADR-0002;
  - un esquema de "información disponible en el origen" para cada fuente;
  - las referencias B0–B3.
- **Archivar versiones del PSMN desde ya:** descarga mensual con fecha y hash. Sin esto, V3 y la latencia real
  quedan sin medir.
- **Activaciones de acción anticipatoria en 2023–2026:** en V2 se registran como anotación. Si la acción reduce el
  desplazamiento donde se activa, el error del modelo en esos distritos y meses no es solo error de predicción.
- **Cambios en la configuración:**
  - en `config.yaml`: `publication_lag: 2`, `horizons: [1, 2, 3]`, `primary_horizon: 2`, `primary_metrics: [mae_log1p_skill_vs_B3, brier_skill_spike_vs_B3]` (jerárquicas);
  - en `06_PREREGISTRATION.md`: §1, §3 y §5.

## Pendiente de verificar

- [ ] Latencia real del PSMN, con al menos 3 versiones mensuales archivadas.
- [ ] Latencias de publicación de FSNAU, SWALIM (CDI) e IPC, cuando se obtengan los datos.
- [ ] Referencia exacta de la evaluación de NRC (2021) en `02_VERIFIED_SOURCES.md`. [VERIFICAR]

## Condiciones para revisar este ADR

- Las versiones archivadas muestran una latencia distinta de 2 meses o revisiones relevantes en meses recientes.
- ACNUR proporciona fechas de publicación o el diccionario de datos.

## Enmienda 1 (2026-10-05) — distribución predictiva y evento de inicio de pico

**Motivo.** Al evaluar B0–B3 en V1 con una binomial negativa NB2 de dispersión global, la dispersión estimada
(alpha 2–10) hizo que la mediana predictiva cayera muy por debajo de la media. El MAE-log1p de la mediana quedó
dominado por la dispersión (B2 3,7; B3 2,4) y no por la precisión: con la media como punto, B0–B3 daban 1,68–1,75.
La cobertura del intervalo del 80 % fue 0,67–0,86.

**Diagnóstico descriptivo** (S2, 2018–2023, sin predictores ni datos de V2):
- el 1 % de las celdas reúne el 44 % de las personas desplazadas, y el 5 % reúne el 72 %;
- los cambios mensuales en log tienen colas pesadas (curtosis en exceso 4,1);
- la desviación típica en log por distrito va de 0,9 a 3,2;
- el 12 % de las celdas son picos (más de 5 veces la mediana de 6 meses), agrupados en el tiempo: 41 meses con
  5 o más distritos con pico.

El proceso es un flujo de fondo con picos ligados a shocks comunes.

**Cambios:**
1. **Distribución predictiva común a todos los modelos:** t de Student sobre z = log1p(y). La escala depende del
   distrito y de la volatilidad reciente (12 meses hasta el corte), y los grados de libertad se estiman por máxima
   verosimilitud. B3 pasa a ser un modelo lineal sobre z (distrito, mes calendario y rezagos de z), en lugar de una
   binomial negativa.
2. **Sin regímenes latentes** (Markov o mezclas). No son identificables con unos 70 meses por distrito y
   absorberían lo que la tesis atribuye a los predictores.
3. **Nuevo evento secundario, "inicio de pico":** y > max(5 × mediana de los 6 meses hasta el corte, 100). Se mide
   respecto a lo conocido en el origen.
4. **Nuevas métricas secundarias:** Brier del inicio de pico; CRPS en log; CRPS ponderado por encima de
   log1p(p90); PIT; resultados por régimen (inicio de pico frente a flujo de fondo) y por año o episodio. El CRPS
   se calcula en log porque una t en escala log no tiene media finita en la escala original; por eso se elimina
   el "cociente de totales".
5. **Sin cambios:** horizonte principal h = 2, métricas principales jerárquicas (MAE-log de la mediana y Brier
   del pico p90), conjuntos V1, V2 y V3.

**Declaración.** El factor 5 y el mínimo de 100 personas se fijaron después del diagnóstico descriptivo del
periodo de desarrollo, y antes de cualquier predictor y de cualquier evaluación en V2. La elección de la
distribución se justifica por coherencia entre métrica y distribución y por calibración, no por la habilidad
relativa frente a B3.

## Enmienda 2 (2026-10-05) — calibración de la escala y congelación de las referencias

**Cambio.** La escala de la t se ajusta con residuos **fuera de muestra**. Para B3, cada residuo viene del ajuste
de B3 en el corte propio de esa fila, es decir, un pronóstico anterior real. Si en ese corte hay menos de 12 meses de
entrenamiento, se usa un residuo de validación cruzada dejando un año fuera, dentro de la ventana de entrenamiento.
Las localizaciones de B0–B2 ya solo usaban información pasada.

**Criterio de aceptación fijado antes de la corrida** (h = 2): cobertura del intervalo del 80 % en [0,75; 0,85] y
ningún decil del PIT > 0,15. Una sola corrección; si no se cumple, se reporta como limitación.

**Resultado (L = 2, bootstrap 1.000, semilla 20261005):**

| Referencia | Cobertura 80 % | Decil PIT máximo | ¿Cumple? |
|---|---|---|---|
| B0 | 0,731 | 0,144 | No (cobertura) |
| B1 | 0,772 | 0,152 | No (PIT, por poco) |
| B2 | 0,721 | 0,176 | No |
| B3 | 0,754 | 0,158 | No (PIT, por poco) |

La cobertura de B3 sube de 0,665 a 0,754. Ninguna referencia cumple el criterio completo. **En las cuatro, el
exceso de masa está en el decil superior del PIT (0,14–0,18):** los valores observados caen por encima de la
distribución predictiva más de lo esperado. Es una subestimación sistemática de la cola superior, coherente con que
las referencias no pueden anticipar picos provocados por shocks. No es un fallo técnico corregible sin información
nueva. **Se reporta como limitación y no se hace una segunda ronda de ajustes.**

**Consecuencia para la comparación.** Con B3 calibrado de forma honesta, B2 (media del distrito) supera a B3 en las
métricas probabilísticas: Brier del pico +0,051 [0,014; 0,092], Brier del inicio de pico +0,049 [0,013; 0,092] y
CRPS ponderado +0,143 [0,090; 0,206]. En MAE-log quedan empatados (−0,015 [−0,045; 0,011]). Pendiente de decisión
del doctorando: qué referencia se usa como comparador en V2 (ver `01_STATUS.md`).

**Reproducibilidad.** Corrida en un entorno Python 3 con pandas 2.3.3, scipy 1.15.3 y numpy, a partir de
`data/processed/outcome_panel.csv` y `config/config.yaml`. Hashes SHA-256: `v1_summary_lag2.csv`
71b4ffa30906a9cd70ff8ce7afcc65128d577370ccea7e0d43a8d8136d5f480b; `v1_predictions_lag2.csv`
2d20f33264be33eca9597bf959387be343e46838093345e94a92f02f60729bb4.

## Enmienda 3 (2026-10-05) — comparador por métrica y congelación de las referencias

Se fija como comparador **la referencia más fuerte en cada métrica principal según V1** (desarrollo):
- métrica 1 (habilidad MAE-log1p, h = 2): **B3** (empata con B2; ya estaba pre-especificada);
- métrica 2 (Brier skill del pico p90, h = 2): **B2** (supera a B3: +0,051 [0,014; 0,092]).

Sube el listón, se decide en desarrollo y antes de cualquier evaluación en V2. Las referencias B0–B3 quedan
**congeladas** (código `scripts/analysis/baselines_v1.py`; resultados en `outputs/baselines_v1/` con los hashes de la
enmienda 2; registro en `config/config.yaml`, bloque `baselines_frozen`). Cualquier cambio posterior es una
desviación que debe declararse.
