# 04 — Metodología, modelos y métricas

Punto de partida: capítulo 5 de `thesis/chapters/00_documento_base_v2026-10.md`. Este archivo registra
las decisiones a medida que se toman (cada una con su ADR).

## Variable respuesta
**Pendiente (ADR-0001).** Candidato principal: llegadas semanales del ETT nacional (oct-2023 →). Antes de
decidir se evaluarán fuentes externas más largas (p. ej., UNHCR-PRMN).

## Modelos
Escalera de complejidad justificada por n:
1. **Referencias:** persistencia, media estacional y climatología por distrito.
2. **Modelos simples:** lineales y de conteo (Poisson, binomial negativa); valla o inflación de ceros solo si
   los ceros se observan.
3. **Ensambles regularizados:** profundidad limitada.
4. **Espaciotemporales bayesianos:** INLA/BYM.
5. **Deep learning:** solo si el tamaño de muestra lo justifica; no previsto.

El modelo de gravedad requiere flujos origen-destino completos, que el ETT no tiene.

## Validación
- Origen móvil (rolling-origin), exclusión de distritos y exclusión de eventos (p. ej., Deyr 2023).
- Test prospectivo con semanas posteriores a la congelación del pre-registro.
- Nunca K-fold aleatorio para evaluar; solo como diagnóstico del sesgo optimista (H3).

## Métricas
- Skill frente a persistencia y media estacional.
- Recall de picos o zonas críticas.
- Calibración (diagramas de fiabilidad).
- Pérdida asimétrica.
- Intervalos de predicción.
- Equidad del error, separando el error del modelo del sesgo de observación.

La métrica principal se fija en el pre-registro.

## Controles de leakage
- Umbrales y climatologías CHIRPS calculados solo con datos de entrenamiento. Los CSV derivados de
  `data/raw/CHIRPS` usan 1995–2025 completo y quedan excluidos.
- ACLED: el extracto es una sola versión, con modificaciones posteriores al evento (mediana 1.199 días).
  Usar rezagos conservadores o versiones sucesivas; documentar la regla en un ADR.
- IPC: distinguir clasificación actual y proyección; usar según la fecha de publicación.
- Rezagos de la variable respuesta: permitidos si estaban publicados en el origen de predicción (considerar
  la latencia de publicación del DTM).

## Registro "qué NO prometer"
- Una serie mensual DTM por distrito 2015–2024 (no existe como serie homogénea).
- Flujos origen-destino completos: el ETT registra solo el origen de la mayoría.
- Cobertura nacional del desplazamiento: el ETT cubre centros urbanos priorizados.
- Ceros observados: el ETT no registra semanas sin llegadas.
- Volúmenes por causa exactos: la causa es la principal de la mayoría, según informantes clave.
- Interpretación causal de importancias (SHAP, PDP).
