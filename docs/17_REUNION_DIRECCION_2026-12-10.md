# 17 — Reunión con la dirección de tesis (2026-12-10): avances y decisiones solicitadas

## 1. Qué se ha hecho desde el último seguimiento (fase de desarrollo, 8–9 de diciembre)

| Paso | Resultado | Evidencia |
|---|---|---|
| Estado del arte | Bibliografía de la carpeta del proyecto clasificada (43 archivos) y búsqueda de literatura 2025–2026; 17 referencias nuevas verificadas | `docs/13`, `docs/02` §A3 |
| D1 — Limpieza y consolidación | Código en un paquete con 32 pruebas automáticas; reproduce exactamente los resultados de octubre | `docs/14` |
| D2 — Predictores | Clima (CHIRPS, ERA5-Land, NDVI), conflicto (ACLED), vulnerabilidad (FEWS NET, precios FSNAU), población y medios de vida; datos hasta oct/nov-2026 | ADR-0004, notas 2–6 |
| D3 — Matriz de diseño | 76 distritos × 108 orígenes, 58 predictores, sin variable objetivo; 0 violaciones de corte y prueba de truncamiento superada | `docs/16` |
| D4 — Pre-registro | Completo y listo para congelar (modelos, selección, métricas, sensibilidades, interpretaciones) | `docs/06` |

**Ningún predictor se ha relacionado todavía con el desplazamiento.** Eso empieza después de congelar el pre-registro.

## 2. Hallazgos que conviene conocer

1. **Error de datos detectado y corregido:** la extracción ACLED de abril repetía la mayoría de los eventos de Somalia y
   la tabla de conflicto los contaba casi dos veces. No afectaba a ningún resultado (no se había usado en modelos).
2. **Precios WFP en HDX desactualizados** (terminan en 2021): se usan los precios de FSNAU vía la API pública de FEWS NET.
3. **IPC oficial en HDX solo desde 2021:** la serie de inseguridad alimentaria es la clasificación compatible con IPC de
   FEWS NET (2016–2026, un solo instrumento); el IPC oficial queda como sensibilidad.
4. **Revisiones del PSMN pequeñas** (≤ 1 % en 3 meses recientes) y latencia de 2 meses confirmada con dos exportaciones:
   resultado útil para el artículo P1.
5. **Trabajo cercano:** ACNUR y el Luxembourg Institute of Science and Technology pronostican desplazamiento por
   inundación con el PSMN (sin publicación revisada localizada); Tárraga et al. (2024) usan el mismo dato con
   descubrimiento causal. La tesis se diferencia por la evaluación pre-registrada con latencia real, la medición como
   fuente de incertidumbre y la verificación de umbrales de acción anticipatoria.
6. **DMI:** la fuente anterior dejó de actualizarse; se recalculó la serie completa con ERSSTv5 (NOAA).

## 3. Decisiones que se solicitan

1. **Visto bueno a los ADR-0001 a 0004** (variable respuesta, ceros y distritos, tarea y validación, modelos y predictores).
2. **Visto bueno al pre-registro** (`docs/06`) para congelarlo justo después de la reunión. Puntos a confirmar:
   - especificación confirmatoria única elegida en V1 con la regla de §6;
   - prueba jerárquica en V2 (MAE-log1p frente a B3; después Brier del pico frente a B2);
   - las cuatro decisiones de construcción de §4.
3. **Revista para el primer artículo (P1, medición PRMN frente a DTM)** y **dos congresos internacionales** (requisito
   del DAD).

## 4. Próximos pasos tras la reunión

1. Incorporar las observaciones de la dirección y congelar el pre-registro (tag git).
2. D5: ajustar M1–M3 en V1 y elegir la especificación.
3. D6: evaluación confirmatoria en V2 (una sola vez); V3 en marcha con exportaciones mensuales del PSMN.
4. En paralelo: redacción de P1.
