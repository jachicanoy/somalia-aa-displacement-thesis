# ADR-0002 — Regla de cero o faltante, conjunto de distritos y resolución temporal

**Estado:** Aceptada por el doctorando (2026-10-05). Pendiente del visto bueno de la dirección de tesis.
**Implementación:** `config/config.yaml` (bloques `observation_rule` y `district_set`) y `config/district_set_S2.csv`.
**Depende de:** ADR-0001 (variable respuesta: desplazamiento reportado por distrito de origen, PRMN/PSMN, mensual).
**Evidencia:** `scripts/analysis/adr0002_coverage.py` → `outputs/adr0002/`.

> Esta decisión se toma **antes de entrenar cualquier modelo**. El script solo describe el proceso de
> observación: no calcula ningún resultado predictivo y no usa métricas de desempeño para elegir la regla.

## Contexto

### 1. El PRMN/PSMN no registra ceros

Un distrito-mes sin fila puede significar que nadie salió o que nadie fue registrado. La concordancia de P1 mostró
cuánto pesa esto: Spearman PRMN–ETT 0,23 con las celdas observadas y ≈ 0 si las celdas vacías se rellenan con cero.

### 2. El origen se observa a través de la red de llegada

Las salidas desde el distrito *o* solo se cuentan si las personas llegan a un distrito *d* monitoreado. La
observabilidad de un origen depende, por tanto, de **qué distritos de llegada están activos**, no de si el origen
tiene monitores.

### 3. Resultados del script (universo: 76 claves de distrito, con Banadir como una sola; 128 meses)

**Cobertura media mensual por periodo**

| Periodo | Distritos de llegada activos (mes t) | Ídem, ventana t−2…t | Orígenes con registro | Individuos/mes |
|---|---|---|---|---|
| Sensibilidad 2016–17 | 34,4 | 45,1 | 55,9 | 56.000 |
| Desarrollo 2018–23 | 51,4 | 62,1 | 67,8 | 119.000 |
| Prueba 2024–26 | 42,2 | 52,0 | 57,3 | 61.300 |

**Exposición de detección del origen.** E[o,t] = Σ_d w[o,d] · activo[d,t]. Los pesos w[o,d] son la proporción de
las salidas de *o* que llegaron a *d* en **2018–2023** (nunca se usan datos de prueba). "Activo" significa al menos
un registro de llegada en t−2…t, es decir, solo información pasada.

| Periodo | p10 | p25 | Mediana |
|---|---|---|---|
| Sensibilidad 2016–17 | 0,09 | 0,32 | 0,94 |
| Desarrollo 2018–23 | 0,48 | 0,97 | 1,00 |
| Prueba 2024–26 | 0,17 | 0,63 | 0,99 |

**La pérdida de detección en 2024–26 se concentra en distritos concretos**, sobre todo del noroeste (Somaliland)
y del centro:

- Berbera y Gebiley: 0 % de meses con E ≥ 0,8 en prueba.
- Zeylac, Baki, Lughaye, Hargeysa y Borama: 28–44 %.
- Ceelbuur, Xarardheere, Ceeldheer, Tayeeglow, Hobyo y Baraawe: 9–31 %.

Para estos distritos, un mes vacío en 2024–26 **no puede interpretarse como cero**.

**Efecto de cada regla sobre el panel**

| Regla | Periodo | Celdas usadas | % imputado como cero |
|---|---|---|---|
| R0: solo celdas observadas | Desarrollo / Prueba | 89 % / 75 % | 0 |
| R1: todas las vacías = 0 | Desarrollo / Prueba | 100 % / 100 % | 10,7 / 24,6 |
| R2: cero si E ≥ 0,8; si no, faltante | Desarrollo / Prueba | 95 % / 86 % | 6,5 / 12,0 |

Con R1, una cuarta parte del periodo de prueba serían ceros, en buena parte fruto de la caída de cobertura y no
de ausencia de desplazamiento. Un modelo parecería acertar "no hay desplazamiento" cuando solo detecta "no hay
monitoreo".

**Clave semanal.** `YrWeek` = año + número de semana sin relleno (0…53). La semana 0 es parcial. 101 de 566
semanas aparecen en más de un `Month End`, de modo que la serie semanal debe agregarse por `YrWeek`, no por mes.

## Opciones consideradas

### A. Regla de cero o faltante

| Opción | A favor | En contra |
|---|---|---|
| R0 solo observadas | No inventa ceros | Sesgo: excluye justo los meses de poco desplazamiento; el modelo nunca ve "calma" |
| R1 todo cero | Panel completo y simple | Confunde ausencia de monitoreo con ausencia de desplazamiento; infla el acierto en prueba |
| **R2 exposición** | Separa cero plausible de no observado con información solo pasada; reproducible | Umbral (0,8) elegido a priori; la exposición es un proxy de monitoreo, no un registro oficial |

### B. Conjunto de distritos

| Opción | Distritos | Comentario |
|---|---|---|
| S1 todos con máscara R2 | 76 | Máxima cobertura; las celdas no observables quedan como faltantes |
| **S2 estables en desarrollo** (≥ 80 % de meses con E ≥ 0,8 en 2018–23) | 52 | Se define **solo con el periodo de desarrollo**: no usa información de prueba |
| S3 estables en desarrollo y prueba | 32 | Usa información del periodo de prueba para elegir distritos: solo como sensibilidad |

### C. Resolución temporal

| Opción | Comentario |
|---|---|
| **Mensual principal** | Encaja con la anticipación de sequía (1–3 meses) y con los predictores mensuales (FSNAU, CDI) |
| Semanal secundaria | Solo para inundaciones (anticipación de días a semanas); agregada por `YrWeek` |

## Decisión

1. **Regla R2.** Una celda distrito-mes sin registro es **cero** si E_back3[o,t] ≥ 0,8 y **faltante** si no.
   - Las celdas faltantes se excluyen del entrenamiento y de la evaluación; no se imputan.
   - El umbral 0,8 se fija ahora, a priori. Como sensibilidad se reportan 0,6 y 0,9 y la regla R0. Las
     sensibilidades no se usan para elegir el umbral.
   - Los pesos w se calculan con 2018–2023 y quedan congelados.
2. **Conjunto principal S2** (52 distritos, definidos con datos de desarrollo), con la máscara R2 en cada celda. S1
   y S3 se reportan como sensibilidad.
3. **Resolución mensual principal.** Análisis semanal secundario solo para inundaciones, agregado por `YrWeek`. Se
   decidirá en un ADR posterior si entra en la tesis.
4. **Covariable de observación.** E_back3 se guarda como variable del proceso de observación, para describirla y
   estratificar errores. No entra como predictor del desplazamiento.

## Consecuencias

- **Validación.** Las métricas en el periodo de prueba se calculan solo sobre celdas observables. Se reporta qué
  fracción del periodo de prueba queda fuera y en qué distritos, y los resultados de prueba no se generalizan a los
  distritos de baja detección (sobre todo del noroeste).
- **Leakage.** La regla usa solo información pasada (t−2…t) y pesos del periodo de desarrollo. La variante centrada
  (t−2…t+2) queda solo como descriptiva.
- **P1.** Responde a RQ3: la regla de cero cambia la concordancia y el panel que vería un modelo.
- **Configuración.** Se añade al bloque `outcome` de `config/config.yaml` cuando se acepte.
- **Limitación.** La actividad de llegada es un proxy de monitoreo: un distrito monitoreado sin llegadas ese mes
  aparece como inactivo. La respuesta de ACNUR sobre la huella de monitoreo (correo del 2026-10-05) podría sustituir
  el proxy por una lista oficial de distritos monitoreados por periodo.

## Pendiente de verificar

- [ ] Concordancia de las 76 claves con los límites administrativos oficiales (COD-AB de OCHA, 74 distritos más
      Banadir). [VERIFICAR]
- [ ] Cómo reparte el PSMN entre `Month End` las semanas que cruzan dos meses (diccionario solicitado a ACNUR).

## Condiciones para revisar este ADR

- ACNUR proporciona la lista oficial de distritos monitoreados por periodo.
- La versión del PSMN cambia de forma que altere los pesos o la cobertura de 2018–2023.
