# 00 — Carta del proyecto

## Propósito
Desarrollar y evaluar modelos predictivos de desplazamiento interno en Somalia que integren señales
climáticas (sequía, inundación), de conflicto y de vulnerabilidad, con pronósticos a 1–3 meses útiles para
la acción anticipatoria (AA) y los sistemas de alerta temprana (EWS), evaluados con métricas orientadas a la
decisión y un análisis de equidad del error.

## Brechas que la tesis aborda
1. Ausencia de un modelo predictivo multi-amenaza (sequía, inundación, conflicto) con horizonte prospectivo.
2. Subutilización de la granularidad subnacional del DTM.
3. Ausencia de análisis de equidad del error de predicción (aporte más original).

## Objetivos
- **O1** Integración de datos por evento y región (amenaza, exposición/vulnerabilidad, movilidad).
- **O2** Ingeniería de características: umbrales, anomalías, rezagos, interacciones (amenaza × pobreza / accesibilidad / conflicto).
- **O3** Comparación de familias de modelos proporcional al tamaño muestral (baselines, ensambles regularizados, INLA/BYM; DL solo si los datos lo justifican).
- **O4** Evaluación orientada a la decisión: recall de hotspots, calibración, pérdida asimétrica, incertidumbre.
- **O5** Interpretabilidad (SHAP, PDP/ICE) y equidad del error.
- **O6** Traducción a AA y planificación humanitaria (HRP).

## Preguntas e hipótesis
- **PI1/H1** La intensidad de la amenaza sola es insuficiente; vulnerabilidad, acceso y conflicto mejoran la predicción.
- **PI2/H2** Inundaciones → picos inmediatos; sequía → mejor capturada con rezagos y proxies de medios de vida.
- **PI3/H3** La validación consciente del dominio (leave-one-region/event-out) degrada el desempeño frente a particiones aleatorias.
- **PI4/H4** La incertidumbre calibrada mejora decisiones de asignación aun con precisión puntual similar.

## Diseño
Por definir en este proyecto (unidad espacial, periodo, variable respuesta, conjunto de prueba), cada decisión con su ADR.

## Productos
Tesis doctoral + ≥2 artículos (ver `03_PUBLICATION_PLAN.md`) + repositorio reproducible con DOI.
