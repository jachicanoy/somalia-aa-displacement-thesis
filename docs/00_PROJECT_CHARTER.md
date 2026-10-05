# 00 — Carta del proyecto

> Versión 2026-10-03, revisada tras la auditoría de datos (`07_AUDITORIA_DATOS_RAW_TECNICO.md`).
> Debe ser coherente con `thesis/chapters/00_documento_base_v2026-10.md`.

## Propósito
Evaluar hasta qué punto, y bajo qué condiciones, la información sobre amenazas climáticas (sequía,
inundación), conflicto, vulnerabilidad y características territoriales permite anticipar patrones de
desplazamiento interno en Somalia. Los modelos se evalúan fuera de muestra frente a referencias
apropiadas, con validación pre-registrada. Se analiza además en qué condiciones los pronósticos podrían
apoyar la acción anticipatoria (AA) y los sistemas de alerta temprana (EWS). El horizonte de predicción
(semanas o meses) se fijará cuando se decida la variable respuesta (ADR-0001).

## Brechas que la tesis aborda (pendientes de revisión sistemática)
1. Escasez de evaluaciones fuera de muestra de modelos multi-amenaza (sequía, inundación, conflicto) con
   horizonte definido y comparados con referencias ingenuas.
2. Tratamiento insuficiente del **proceso de observación** de los datos de desplazamiento: cobertura
   intencional, cambios de instrumento y datos faltantes no aleatorios.
3. Ausencia de análisis de la equidad del error que separe el error del modelo del sesgo de observación.

## Objetivos
- **O1** Integración reproducible de datos en una unidad espacio-temporal definida por ADR, documentando el
  proceso de observación y la disponibilidad temporal de cada variable.
- **O2** Ingeniería de características sin leakage: umbrales, anomalías, rezagos e interacciones calculados
  solo con información disponible en el origen de predicción.
- **O3** Escalera de modelos proporcional a n: referencias (persistencia, media estacional) → lineales y de
  conteo → ensambles regularizados → espaciotemporales bayesianos. Deep learning solo si los datos lo
  justifican.
- **O4** Evaluación orientada a la decisión, con métricas pre-registradas, siempre frente a las referencias.
- **O5** Interpretabilidad (importancia predictiva, no causal) y equidad del error.
- **O6** Análisis de la cadena predicción → umbral → alerta → acción.

## Preguntas e hipótesis (versión de trabajo; definitivas en `06_PREREGISTRATION.md`)
- **PI1/H1** La información de amenaza sola no supera a la persistencia; añadir vulnerabilidad, acceso y
  conflicto mejora el desempeño fuera de muestra.
- **PI2/H2** Inundaciones: picos de corto plazo; sequía: mejor capturada con rezagos y proxies de medios de
  vida. Limitación: en el ETT la causa es la de la mayoría, según informantes clave.
- **PI3/H3** La validación temporal, espacial o por evento da peor desempeño que las particiones
  aleatorias; estas solo se usan como diagnóstico.
- **PI4/H4** La incertidumbre calibrada mejora decisiones bajo un marco explícito de costes, aun con
  precisión puntual similar.
- Candidata: ¿cuánto condiciona el proceso de observación la capacidad predictiva estimada?

## Diseño
Pendiente de ADR:
- **ADR-0001 (propuesta aceptada, 2026-10-05):** desplazamiento reportado por UNHCR PRMN/PSMN por **distrito de origen** y mes; desarrollo 2018–2023, prueba fuera de tiempo 2024–2026-08; ETT de la OIM como estudio separado.
- **ADR-0002:** unidad espacial (incluido Banadir) y resolución temporal.
- **ADR-0003:** conjunto de prueba; se valora un test prospectivo.

Hechos que condicionan el diseño (auditoría del 2026-10-03):
- no existe en disco una serie DTM homogénea 2015–2024;
- el ETT nacional (oct-2023 →) cubre el 21,7 % de las celdas distrito-semana y solo 5 distritos tienen
  registro casi continuo;
- los ceros no se registran.

## Productos
Tesis doctoral, ≥2 artículos (ver `03_PUBLICATION_PLAN.md`) y repositorio reproducible con DOI.
