# 05 — Protocolo de reproducibilidad

- Semilla global en `config/config.yaml`.
- Manifiesto SHA-256 de `data/raw` (`scripts/hash_data.py`); `--check` antes de cada corrida de modelos.
- Entorno: `environment.yml` (fijar versiones exactas al congelar resultados).
- Datos fuera de git; código, documentos y manifiesto en git (GitHub privado → público con DOI Zenodo).
- Decisiones metodológicas → ADR en `docs/decisions/`.
