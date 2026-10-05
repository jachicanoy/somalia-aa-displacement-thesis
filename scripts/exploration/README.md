# scripts/exploration — Step 0: raw-data audit

Descriptive, exploratory scripts. They only READ `data/raw/` and write to `outputs/exploration/`.
No modelling. Findings are documented in `docs/07_AUDITORIA_DATOS_RAW_TECNICO.md` (technical, ES)
and `docs/08_AUDITORIA_DATOS_RAW_RESUMEN.md` (non-technical, ES).

| Script | Purpose |
|---|---|
| `_common.py` | Paths, instrument classification, Excel header/sheet detection |
| `01_inventory.py` | Hash-stamped inventory of raw files and Excel sheets, by instrument |
| `02_dtm_schemas.py` | Main sheet, columns and producer methodology text of every DTM workbook |
| `03_ett_national.py` | ETT national tracker: record structure, coverage, zeros, causes, revisions |
| `04_other_dtm_instruments.py` | MT 2016-17, ETT Bay/Gedo, Baseline-2: concept, coverage, chainability |
| `05_acled.py` | ACLED coverage, geo/time precision, reporting latency |
| `06_chirps.py` | Audit of the CHIRPS-derived CSVs (thresholds, flags, unit) |
| `07_spatial_keys.py` | District names/codes across sources; crosswalk needs |
| `08_timeline.py` | All sources on one time axis (needs output of step 03) |
| `10_unhcr_microdata_catalog.py` | UNHCR Microdata Library (NADA API) catalogue for Somalia (needs internet) |
| `11_prmn_2026.py` | PRMN/PSMN Power BI export (to Aug-2026): revisions vs HDX, footprint, OD density, vs ETT national |
| `09_prmn.py` | UNHCR PRMN (HDX): structure, reasons, footprint, OD, spatial keys, PRMN vs ETT Bay |

Run from the repository root, in order: `python scripts/exploration/01_inventory.py` ... `09_prmn.py`.
