# Modeling Human Mobility in Emergencies — Somalia

PhD thesis in Data Science, Universidad Loyola Andalucía. Author: Jerson A. Achicanoy.

Predictive modelling of climate- and conflict-induced internal displacement in Somalia for early warning
and anticipatory action, with pre-registered out-of-sample validation.

## Repository layout

| Path | Content |
|---|---|
| `CLAUDE.md` / `AGENTS.md` | Rules for AI coding agents (non-negotiables, reproducibility) |
| `docs/` | Governance: charter, status, verified sources, publication plan, methods, reproducibility, pre-registration, ADRs |
| `thesis/` | Thesis manuscript (Spanish), one Markdown file per chapter |
| `config/config.yaml` | Pipeline configuration (seed, paths) |
| `src/somdisp/` | Python package: ingestion, harmonisation, features, models, evaluation |
| `scripts/` | Entry points (e.g. `hash_data.py`) |
| `data/` | Local only, git-ignored. `data/MANIFEST.sha256` is tracked |
| `tests/` | pytest suite |

## Data

Raw data is **not** distributed. Sources: IOM DTM Somalia, CHIRPS, ACLED, IPC/FSNAU, WorldPop.
Users must obtain them under each provider's terms. Integrity is checked against `data/MANIFEST.sha256`.

## Reproducibility

```bash
conda env create -f environment.yml
conda activate somdisp
python scripts/hash_data.py --check
pytest
```

Seed: `20170101`. A Zenodo DOI will be minted at release.

## License

To be defined before public release (code: MIT or Apache-2.0; text: CC BY 4.0 suggested).
