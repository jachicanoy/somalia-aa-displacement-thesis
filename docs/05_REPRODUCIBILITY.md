# 05 — Protocolo de reproducibilidad

- Semilla global en `config/config.yaml`.
- `data/raw` solo contiene descargas originales y es de solo lectura. El material previo al reinicio está en
  `legacy/` (no confiable, ignorado por git).
- Manifiesto SHA-256 de `data/raw` (`scripts/hash_data.py`); `--check` antes de cada corrida de modelos.
  **Pendiente:** generarlo después de decidir si `data/raw` se reorganiza por instrumento.
- Procedencia: cada archivo de `data/raw` debe tener entrada en `02_VERIFIED_SOURCES.md` §B (URL, fecha de
  acceso, versión y licencia).
- CHIRPS: se descarga la fuente original y los índices se generan con código versionado en `src/somdisp`.
  Los CSV derivados actuales no se usan (umbrales con información futura, indicadores no documentados).
- ACLED: se guarda cada descarga con su fecha en el nombre y nunca se sobrescribe; la política de versiones
  y rezagos se fija en un ADR.
- Exploración: `scripts/exploration/` (salidas en `outputs/exploration/`; tablas derivadas fuera de git).
- Entorno: `environment.yml` (Python 3.11; fijar versiones exactas al congelar resultados). La auditoría
  del 2026-10-03 se ejecutó con Python 3.10.12 local: alinear el entorno.
- Datos fuera de git; código, documentos y manifiesto en git (GitHub privado → público con DOI de Zenodo).
- Decisiones metodológicas → ADR en `docs/decisions/`.
