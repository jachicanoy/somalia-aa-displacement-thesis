# 11 — Registro de uso de IA generativa

Base para el documento **1I** (Declaración sobre uso de la IA en la Tesis Doctoral) y para la "Declaración
de uso de herramientas de IA generativa" de la memoria. Niveles según la *Guía de uso de IA* de la
Escuela de Doctorado (14-04-2026): 1 = mejora de contenido propio; 2 = contenido creado a partir de
material original de la tesis; 3 = contenido nuevo (requiere citar e incluir prompts).

Regla del proyecto:
- Todo texto que llegue a `thesis/` y haya sido producido con IA se registra aquí con su nivel.
- Lo que sea de **nivel 3** no pasa a la memoria sin reescritura propia, o se cita con sus prompts.
- La revisión y la responsabilidad finales son del doctorando.

Referencia APA de la herramienta (ajustar la versión al cierre):
Anthropic. (2026). *Claude* (claude-opus-5-5) [Large language model, entorno Cowork]. https://claude.ai/

| Fecha | Herramienta | Finalidad | Nivel | Apartado afectado | Revisado por el doctorando |
|---|---|---|---|---|---|
| 2026-10-03 | Claude (Cowork) | Auditoría de `data/raw`: scripts de exploración 01–09 y lectura de la metodología de los productores | 2 (análisis exploratorio sobre datos del proyecto; código revisable) | `scripts/exploration/`, `docs/07`, `docs/08` | Pendiente |
| 2026-10-03 | Claude (Cowork) | Revisión del documento base: corrección de afirmaciones, marcadores [VERIFICAR] y reformulación de objetivos e hipótesis | 1–2 (sobre texto propio de marzo de 2026) | `thesis/chapters/00_documento_base_v2026-10.md` | Pendiente |
| 2026-10-03 | Claude (Cowork) | Redacción nueva de §3.2 (instrumentos DTM y PRMN), §6.1 (interpretaciones pre-declaradas) y nota de §5.5 | **2–3** (redactado por la IA a partir de la auditoría) | Ídem | **Reescribir o citar antes del depósito** |
| 2026-10-03 | Claude (Cowork) | Búsqueda de fuentes de datos (PRMN, Jetson, UCDP, SWALIM…) | 2 (las fuentes se verifican de forma independiente) | `docs/09` | Pendiente |
| 2026-10-03 | Claude (Cowork) | Lectura y síntesis de la normativa de tesis de la ULoyola | 2 | `docs/10` | Pendiente |
| 2026-10-05 | Claude (Cowork) | Auditoría del PRMN/PSMN 2026 (scripts 10–11) y redacción del ADR-0001 a partir de las decisiones del doctorando | 2 | `docs/decisions/ADR-0001-variable-respuesta.md`, `docs/07` (Pasos 10–11) | Pendiente |
| 2026-10-05 | Claude (Cowork) | Búsqueda bibliográfica y plan del artículo P1 | 2 | `docs/articulos/P1_plan_articulo_medicion.md` | Pendiente |
| 2026-12-08 | Claude | Inventario y síntesis de `docs/bibliografia/`, búsqueda web de literatura sobre desplazamiento y clima, verificación de DOI en Crossref | 2 (síntesis; las fuentes se leen y verifican de forma independiente) | `docs/13_ESTADO_ARTE_2026-12.md`, `docs/02_VERIFIED_SOURCES.md` §A3 | Pendiente |
| 2026-12-08 | Claude | D1: paquete `src/somdisp`, pruebas pytest, verificación de reproducción, manifiesto y diccionarios (traslado de código existente; sin decisiones metodológicas nuevas) | 2 (código revisable; resultados verificados frente a los congelados) | `src/somdisp/`, `tests/`, `scripts/pipeline/`, `docs/14` | Pendiente |
| 2026-12-08 | Claude | D2 (F4): descarga de FEWS NET/IPC/WFP, módulo `somdisp.fewsnet`, pruebas y nota de implementación 2 del ADR-0004 (decisiones A1, B1 y C tomadas por el doctorando) | 2 | `src/somdisp/fewsnet.py`, `docs/decisions/ADR-0004…` | Pendiente |
| 2026-12-08 | Claude | D2: CHIRPS migrado y actualizado, covariables estáticas (WorldPop, zonas FEWS NET), script GEE y guía de descargas manuales | 2 | `src/somdisp/chirps.py`, `static.py`, `scripts/gee/`, `docs/15` | Pendiente |
| 2026-12-09 | Claude | D2: verificación e integración de GEE, ACLED y PSMN; corrección de la duplicación de ACLED | 2 | `src/somdisp/gee.py`, `acled.py`, `scripts/pipeline/d2_*` | Pendiente |
| 2026-12-09 | Claude | D3: módulo `somdisp.features`, matriz de diseño as-of, pruebas de leakage (corte, truncamiento, concordancia con B3), actualización de ONI/DMI | 2 | `src/somdisp/features.py`, `docs/16` | Pendiente |
| 2026-12-09 | Claude | D4: redacción del pre-registro v0.9 a partir de los ADR y de las decisiones del doctorando; documento para la reunión con la dirección | 2–3 (redactado por la IA; revisar antes de congelar) | `docs/06`, `docs/17` | Pendiente |
