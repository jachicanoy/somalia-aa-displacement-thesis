# ADR-0001 — Fuente y definición de la variable respuesta

**Estado:** Propuesta aceptada por el doctorando (2026-10-05). Pendiente del visto bueno de la dirección
de tesis. · **Fecha:** 2026-10-05

## Contexto

La tesis evalúa hasta qué punto, y bajo qué condiciones, la información sobre clima, conflicto y
vulnerabilidad permite anticipar el desplazamiento interno en Somalia. Antes de modelar hay que fijar
**qué se predice**, porque de ello dependen la unidad de análisis, la validación, las métricas y el
control del leakage. La auditoría de datos (`docs/07_AUDITORIA_DATOS_RAW_TECNICO.md`, Pasos 01–11) mostró:

1. **IOM DTM** está formado por varios instrumentos no equivalentes: stock 2016–17 con cobertura
   creciente, Flow Monitoring, instantáneas Baseline 2 y ETT. El ETT nacional (oct-2023 →) es el único con
   llegadas semanales y causa, pero cubre solo el 21,7 % de las celdas distrito-semana, tiene 5 distritos
   con registro casi continuo, no registra ceros y depende de la financiación.
2. **UNHCR PRMN**, ahora "Protection and Solutions Monitoring Network (PSMN)", registra flujos de
   desplazamiento por semana, distrito de salida, distrito de llegada y motivo. La exportación del
   tablero Power BI (descargada el 2026-10-03) cubre **ene-2016 → ago-2026**, 128 meses sin huecos.
   - **Huella de monitoreo:** estable en 2018–2023 (50–54 distritos de llegada y 64–70 de origen al mes);
     reducida en 2024–2026 (39,5–46,5 de llegada y 53,5–65,5 de origen).
   - **El lado de origen es mucho más denso** (tabla de abajo): los orígenes los declaran personas que
     llegan a puntos monitoreados, aunque el distrito de origen no tenga monitores.
   - **Hay revisiones retrospectivas:** frente a la versión de HDX (hasta ago-2023), 2016 baja un 26 % y
     desde 2017 las diferencias son ≤ 2 %.
   - Sin ceros. Distribución muy asimétrica: individuos por distrito de origen y mes con registro,
     2018–2023: mediana 200, p90 ≈ 2.200, p99 ≈ 30.000, máximo ≈ 257.000.
3. **Concordancia entre instrumentos** en el lado de llegada: PRMN frente a ETT nacional, Spearman 0,12
   (269 distrito-mes); PRMN frente a ETT Bay, 0,24 (31 distrito-mes). No miden lo mismo.

| Panel PRMN/PSMN | Periodo | Celdas con registro | Distritos con ≥ 75 % de meses |
|---|---|---|---|
| Por distrito de llegada | 2018-01 → 2023-12 | 66,9 % | 38 |
| **Por distrito de origen** | **2018-01 → 2023-12** | **88,5 %** | **66** (47 con ≥ 90 %) |
| Por distrito de llegada | 2024-01 → 2026-08 | 58,8 % | 26 |
| **Por distrito de origen** | **2024-01 → 2026-08** | **75,5 %** | **46** |

## Opciones consideradas

| Opción | A favor | En contra | Valoración |
|---|---|---|---|
| A. ETT nacional (DTM) como variable principal | Semanal, reciente, causa registrada | Serie corta (2023–26), pocos distritos, cobertura intencional y cambiante, sin ceros | Insuficiente como estudio principal |
| B. PRMN de HDX (2016 → ago-2023) | Licencia CC BY, pública | Ya superada por la versión 2026; sin periodo fuera de tiempo reciente | Se conserva solo para analizar revisiones |
| C1. PRMN/PSMN 2016 → 2026, **por distrito de llegada** | Responde a la presión sobre los centros de recepción | Panel menos denso; depende directamente de dónde hay monitores | Secundaria o exploratoria |
| **C2. PRMN/PSMN 2016 → 2026, por distrito de origen** | Panel más denso; cubre orígenes sin monitores; pertinente para la acción anticipatoria (actuar donde se origina el desplazamiento) | Solo cuenta a quienes llegan a puntos monitoreados; huella reducida desde 2024; revisiones | **Elegida** |
| D. Concatenar DTM y PRMN, o instrumentos DTM entre sí | Serie "más larga" | Viola la equivalencia de instrumentos (regla 4 de `CLAUDE.md`); concordancia de 0,12–0,24 | Descartada |
| E. Stock de IDP (Baseline 2, dashboards de población) | Cobertura nacional | Instantáneas y stock, no flujos; sin serie temporal útil | Descartada como variable respuesta; posible denominador o covariable |

## Decisión

1. **Fuente:** UNHCR PRMN/PSMN, exportación del tablero Power BI
   (`data/raw/UNHCR_PRMN/powerbi_2026-09/UNHCR-PRMN-Displacement-Dataset.xlsx`, hoja
   `GitHub_XLSX_Dataset_PRMN_202609`). **Versión congelada:** SHA-256
   `3fc549ce90a970e85cdbca387a221e6ff2772278c459f6a8c7217755d3b23cb5`, descargada el 2026-10-03. Cada
   descarga futura es una versión nueva y nunca sobrescribe la anterior.

2. **Variable respuesta principal:** *desplazamiento reportado con origen en el distrito d durante el mes
   m*. Es la suma de `TotalIndividuals` de todos los registros con `PreviousDistrict = d` y `Month End` en
   el mes m, sumando todos los motivos y todos los distritos de llegada. Se nombra explícitamente como
   **desplazamiento reportado por la red**, no como desplazamiento total.

3. **Variables secundarias:**
   - (a) la misma variable desagregada por motivo (sequía, inundación, conflicto/inseguridad, otro), para
     H2; el motivo es el principal declarado;
   - (b) el lado de llegada (`CurrentMapDistrict`), como análisis exploratorio de la presión en destino.

4. **Periodos:**
   - **Desarrollo** (entrenamiento y validación con origen móvil): **2018-01 → 2023-12**, con huella
     estable.
   - **Prueba fuera de tiempo:** **2024-01 → 2026-08**. Es un régimen de observación distinto (cobertura
     reducida); los resultados se presentarán como desempeño bajo cambio de cobertura.
   - **Prueba prospectiva:** meses publicados después de la congelación del pre-registro.
   - **2016–2017:** solo para análisis de sensibilidad (huella menor; mayores revisiones).

   Los detalles se fijan en `06_PREREGISTRATION.md` (ADR-0003). Declaración: en esta auditoría ya se
   inspeccionaron totales y cobertura de 2024–2026; no se ha examinado la relación con los predictores.

5. **Resolución temporal:** mensual, de forma provisional. La semana (`YrWeek`) existe, pero mezcla
   semanas de informe y el horizonte de la acción anticipatoria encaja mejor con el mes. Se confirmará en
   el ADR-0002.

6. **Meses sin registro:** un distrito-mes sin registros significa "ningún desplazamiento reportado con
   ese origen". **No se tratará automáticamente como cero verdadero ni como dato faltante**: el criterio
   (indicadores de cobertura, conjunto de distritos de análisis) se decidirá en el ADR-0002.

7. **Reglas de limpieza** (en `src/somdisp`, con registro de cuántas filas afecta cada una):
   - sumar todas las filas que comparten mes, distrito y motivo (las filas son conteos parciales);
   - excluir filas con distrito vacío, `nan` o `0`;
   - unificar `Laasqoray` y `Lasqoray`;
   - tabla de correspondencias de nombres con ACLED y DTM (p. ej. Baidoa, Kismayo), versionada en
     `data/dictionaries/`;
   - Banadir se mantiene como un distrito, como aparece en el PRMN y en ACLED.

8. **Estudio secundario:** el ETT nacional (DTM) se analiza como **estudio separado** (llegadas por
   distrito de destino), sin concatenarlo con el PRMN. Su diseño irá en un ADR propio. La comparación entre
   instrumentos es un objetivo en sí misma (capítulo de medición o artículo P1).

## Consecuencias

**Positivas**
- Panel de origen con unos 66 distritos casi completos en 2018–2023 y un periodo fuera de tiempo real
  (2024–2026).
- La variable está alineada con la acción anticipatoria: anticipa dónde se origina el desplazamiento.
- Permite contrastar H2 (por motivo) y estudiar el efecto del proceso de observación (cambio de huella en
  2024).

**Negativas, riesgos y obligaciones**
- **Interpretación:** el resultado es el desplazamiento *reportado* por personas que llegan a puntos
  monitoreados. Puede infra-representar orígenes cuyos desplazados no llegan a esa red. Esto debe constar
  en todas las conclusiones.
- **Cambio de cobertura en 2024–2026:** el desempeño en el periodo de prueba mezcla capacidad predictiva y
  cambio en la observación. Hay que analizarlo con indicadores de cobertura y por subconjuntos de
  distritos con cobertura estable.
- **Revisiones y latencia:** la serie se revisa a posteriori, y la evaluación de NRC (2021) indica 1–2
  meses de demora en el análisis. Los rezagos de la variable respuesta solo pueden usar meses que estarían
  publicados en el origen de predicción. Se fijará una latencia mínima (p. ej., 2 meses) en el
  pre-registro.
- **Distribución muy asimétrica** (mediana 200; p99 ≈ 30.000): favorece modelos de conteo
  (binomial negativa), escalas logarítmicas y métricas para extremos o umbrales. RMSE en escala original
  no debe ser la métrica principal.
- **Licencia de la exportación del tablero sin confirmar:** no redistribuir los datos. Si la licencia no
  permite el uso académico, se usará la versión de HDX (CC BY, hasta ago-2023) y se revisará este ADR.
- Se actualizarán: O1 y la §5.2 del documento base, `00_PROJECT_CHARTER.md`, `04_METHODS_ML_METRICS.md` y
  `config/config.yaml`.

## Condiciones para revisar este ADR
- UNHCR o NRC documentan un cambio de metodología PRMN → PSMN que afecte a la comparabilidad 2018–2023
  frente a 2024–2026.
- La licencia no permite el uso.
- La dirección de tesis propone otra variable principal.

## Evidencia
- `scripts/exploration/03_ett_national.py`, `09_prmn.py`, `11_prmn_2026.py`, con salidas en `outputs/exploration/`.
- `docs/07_AUDITORIA_DATOS_RAW_TECNICO.md` (Pasos 03, 09 y 11) y `docs/09_FUENTES_DATOS_CANDIDATAS.md`.
- UNHCR, *PRMN Notes on methodology* (feb-2017), `data/raw/UNHCR_PRMN/PRMN_notes_on_methodology.pdf`.
- UNHCR, PSMN Somalia dashboard: https://data.unhcr.org/fr/dataviz/440
- NRC (2021) *Evaluation of the PRMN*: https://www.nrc.no/resources/evaluations/evaluation-of-the-protection-and-return-monitoring-network-prmn
