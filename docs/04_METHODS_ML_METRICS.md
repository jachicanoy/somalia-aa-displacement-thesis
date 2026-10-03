# 04 — Metodología, modelos y métricas

Punto de partida: capítulo 5 del documento base (`thesis/chapters/`). Este archivo registra las decisiones
a medida que se toman.

## Modelos
Escalera de complejidad justificada por n: naïve → lineales/conteo → ensambles regularizados →
espaciotemporales bayesianos → DL solo si el tamaño de muestra lo justifica.

## Validación
Espacial / temporal / por evento; nunca K-fold aleatorio sobre datos panel.

## Métricas
Skill vs. naïve, recall de hotspots, calibración, pérdida asimétrica, equidad del error.

## Registro "qué NO prometer"
_(se completa a medida que avanza el proyecto)_
