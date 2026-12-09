# CLAUDE.md — PhD Thesis: Human Mobility in Emergencies (Somalia)

Doctoral thesis (Data Science, Universidad Loyola Andalucía). Author: Jerson A. Achicanoy.
Working title: *Modelamiento de patrones de movilidad humana en situaciones de emergencia — el caso de Somalia*.

Read `docs/01_STATUS.md` at the start of every session and update it at the end.
This project starts from scratch (October 2026). No earlier analysis or result is assumed valid.

## 1. Non-negotiables

1. **Honesty over results.** Never present in-sample fit as predictive skill. No causal language
   ("demuestra", "causa", "valida", "proves") without a causal identification strategy.
2. **Sources.** No reference, figure or statistic enters `thesis/` or a manuscript without a VERIFIED entry
   in `docs/02_VERIFIED_SOURCES.md` (URL/DOI + access date). Never invent or "complete" a citation.
3. **Model complexity follows sample size.** Justify every model family by n and data structure.
4. **Instrument consistency.** Before combining data from different collection rounds or tools, document
   that they measure the same thing. If not, do not concatenate.
5. **Test data is decided before modelling.** The out-of-sample test set and success criteria are fixed in
   `docs/06_PREREGISTRATION.md` before any model is fitted; the test set is not explored until then.
6. **A negative result is a valid result.**
7. **Ask, don't assume,** when a fact, path or decision is ambiguous.
8. **Alignment check before every step.** Before executing any requested task (analysis, document, data request,
   email), state explicitly which thesis objective/question it serves (`docs/00_PROJECT_CHARTER.md`), its
   prerequisites and risks, and wait for the author's confirmation.

## 2. Reproducibility

- Global seed in `config/config.yaml`; never hard-code another.
- Raw data is read-only. Flow: `data/raw → data/interim → data/processed` via code in `src/somdisp`.
- Every raw file is hashed in `data/MANIFEST.sha256` (`python scripts/hash_data.py`).
- No random K-fold on spatio-temporal data; use spatial/temporal/event-aware validation.
- Methodological decisions → ADR in `docs/decisions/` (template `ADR-0000-template.md`).

## 3. Repository conventions

- Code, README, commit messages: **English**. Thesis (`thesis/`) and governance docs (`docs/`): **Spanish**.
- Python ≥3.11, package `src/somdisp`, scripts `scripts/`, tests `tests/` (pytest).
- Data never goes to git; only `data/MANIFEST.sha256` and data dictionaries do.
- Small commits, one concern each. Never commit secrets, raw data or `~$` lock files.
- `data/raw` holds original downloads only. Exploration code goes in `scripts/exploration/` (outputs in
  `outputs/exploration/`). `legacy/` holds pre-restart material: never use or cite it.
- In `thesis/`, mark unverified figures/attributions `[VERIFICAR]` and doubtful references `[SOSPECHOSA]`.

## 4. Writing standards

Expert, natural academic Spanish; UN/humanitarian terminology used precisely (IDP, DTM, IPC, AA, EWS).
No ornamental or AI-sounding prose. Edit minimally when text is already good. Flag what needs validation.

## 5. Response format

1. Main answer / deliverable.  2. Brief observations, only if they add value.
