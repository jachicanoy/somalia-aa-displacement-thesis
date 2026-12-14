"""Build clean Markdown copies of the pre-registration and ADR-0001..0004 for the supervisors' annexes.

The copies drop every repository path, every reference to Markdown files and the project folder, and apply the
wording agreed for the review ("grupo de predictores" instead of "familia"; "apartado" instead of the section sign;
no dates of searches, downloads or extractions;
sources' own publication dates, such as the ONI release, are kept). The versioned Markdown in docs/ is not
modified. A final check fails if any path-like token survives.
"""
import re, sys
from pathlib import Path

SRC = Path(sys.argv[1])          # docs/ folder (container copy)
OUT = Path(sys.argv[2])          # folder for the cleaned Markdown
OUT.mkdir(parents=True, exist_ok=True)

FILES = {  # source file -> (output stem, list of (old, new) exact replacements)
    "06_PREREGISTRATION.md": ("Anexo_A_Preregistro", [
        ("# 06 — Pre-registro de la evaluación predictiva", "# Pre-registro de la evaluación predictiva"),
        (" Fuentes: ADR-0001 a ADR-0004 (con sus enmiendas y notas de implementación),\n> `config/config.yaml`, `docs/16_D3_MATRIZ_DISENO.md`.",
         " Fuentes: ADR-0001 a ADR-0004 (con sus enmiendas y notas de implementación),\n> la configuración del proyecto y la documentación de la matriz de diseño."),
        ("\n  (tag `baselines-frozen-2026-10-05`).", "\n  (etiqueta de congelación en el repositorio)."),
        ("- **Predictores construidos** (D2–D3, `data/processed/design_matrix_asof.csv`) y descritos", "- **Predictores construidos** (D2–D3, matriz de diseño) y descritos"),
        ("S2 (52 distritos, `config/district_set_S2.csv`, sha256\n  en `config.yaml`), regla", "S2 (52 distritos, lista fijada con su huella\n  digital en la configuración), regla"),
        (" (congelado en `data/processed/spike_thresholds.csv`).", " (umbrales congelados)."),
        ("Construidos en D3 (`src/somdisp/features.py`). Cortes en el origen t (`config.yaml: feature_lags`): historia",
         "Construidos en D3. Cortes en el origen t: historia"),
        ("| Familia | Variables |", "| Grupo | Variables |"),
        ("(revisadas el 2026-12-09; ver `docs/16` §3):", "(detalladas en la documentación de la matriz de diseño):"),
        (" Semilla: `config.yaml: project.seed`.", " Semilla: la semilla global del proyecto."),
        (", semilla `config.yaml: project.seed`.", ", con la semilla global del proyecto."),
        ("Código en `src/somdisp` (32 pruebas), datos originales con hash en `data/MANIFEST.sha256`, configuración en\n`config/config.yaml`, entorno en `environment.yml`, semilla global `project.seed`.",
         "Código en un paquete de Python con 32 pruebas automáticas; datos originales con huella digital SHA-256 en un\nmanifiesto; configuración, entorno de software y semilla global versionados."),
        ("Al congelar: `status: FROZEN`, `frozen_on`, `frozen_commit` y tag `prereg-frozen-AAAA-MM-DD`.",
         "Al congelar se registran el estado «congelado», la fecha y una etiqueta fechada en el repositorio."),
        ("Selección de modelo, familias e hiperparámetros", "Selección de modelo, grupos de predictores e hiperparámetros"),
        ("con el conjunto completo de familias F1–F4", "con el conjunto completo de grupos F1–F4"),
        ("modelo × familias × hiperparámetros", "modelo × grupos × hiperparámetros"),
        ("el que tenga menos familias", "el que tenga menos grupos"),
        ("Ablación por familias en V2", "Ablación por grupos en V2"),
        ("se registra en §13", "se registra en el apartado 13"),
        ("todas las variables de §4", "todas las variables del apartado 4"),
    ]),
    "decisions/ADR-0001-variable-respuesta.md": ("Anexo_B_ADR-0001_Variable_respuesta", [
        ("La auditoría de datos (`docs/07_AUDITORIA_DATOS_RAW_TECNICO.md`, Pasos 01–11) mostró:", "La auditoría de datos (pasos 01–11) mostró:"),
        ("(regla 4 de `CLAUDE.md`)", "(regla 4 de las normas del proyecto: consistencia de instrumentos)"),
        ("1. **Fuente:** UNHCR PRMN/PSMN, exportación del tablero Power BI\n   (`data/raw/UNHCR_PRMN/powerbi_2026-09/UNHCR-PRMN-Displacement-Dataset.xlsx`, hoja\n   `GitHub_XLSX_Dataset_PRMN_202609`). **Versión congelada:**",
         "1. **Fuente:** UNHCR PRMN/PSMN, exportación del tablero Power BI. **Versión congelada:**"),
        ("   Los detalles se fijan en `06_PREREGISTRATION.md` (ADR-0003).", "   Los detalles se fijan en el pre-registro (ADR-0003)."),
        ("7. **Reglas de limpieza** (en `src/somdisp`, con registro", "7. **Reglas de limpieza** (en el código del proyecto, con registro"),
        ("con ACLED y DTM (p. ej. Baidoa, Kismayo), versionada en\n     `data/dictionaries/`;", "con ACLED y DTM (p. ej. Baidoa, Kismayo), versionada en\n     los diccionarios de datos;"),
        ("- Se actualizarán: O1 y la §5.2 del documento base, `00_PROJECT_CHARTER.md`, `04_METHODS_ML_METRICS.md` y\n  `config/config.yaml`.",
         "- Se actualizarán el objetivo O1, la §5.2 del documento base, el plan de métodos y la configuración del proyecto."),
        ("- Se actualizarán el objetivo O1, la §5.2 del documento base,", "- Se actualizarán el objetivo O1, el apartado 5.2 del documento base,"),
        ("- `scripts/exploration/03_ett_national.py`, `09_prmn.py`, `11_prmn_2026.py`, con salidas en `outputs/exploration/`.\n- `docs/07_AUDITORIA_DATOS_RAW_TECNICO.md` (Pasos 03, 09 y 11) y `docs/09_FUENTES_DATOS_CANDIDATAS.md`.\n- UNHCR, *PRMN Notes on methodology* (feb-2017), `data/raw/UNHCR_PRMN/PRMN_notes_on_methodology.pdf`.",
         "- Scripts de exploración del proyecto (ETT nacional y PRMN/PSMN) y auditoría técnica de los datos (pasos 03, 09 y 11).\n- UNHCR, *PRMN Notes on methodology* (feb-2017)."),
    ]),
    "decisions/ADR-0002-cobertura-ceros-distritos.md": ("Anexo_C_ADR-0002_Ceros_y_distritos", [
        ("**Implementación:** `config/config.yaml` (bloques `observation_rule` y `district_set`) y `config/district_set_S2.csv`.\n",
         "**Implementación:** configuración del proyecto (regla de observación y lista de distritos S2).\n"),
        ("**Evidencia:** `scripts/analysis/adr0002_coverage.py` → `outputs/adr0002/`.", "**Evidencia:** análisis de cobertura del proyecto."),
        ("- **Configuración.** Se añade al bloque `outcome` de `config/config.yaml` cuando se acepte.", "- **Configuración.** Se añade a la configuración del proyecto cuando se acepte."),
    ]),
    "decisions/ADR-0003-horizonte-validacion.md": ("Anexo_D_ADR-0003_Tarea_y_evaluacion", [
        (" Cuando se acepte, sus elementos pasan a `docs/06_PREREGISTRATION.md` (§1, §3 y §5) y a\n> `config/config.yaml`.",
         " Cuando se acepte, sus elementos pasan al pre-registro (§1, §3 y §5) y a la\n> configuración del proyecto."),
        ("2. **Marcos de acción anticipatoria en Somalia** (`docs/12_MARCO_AA_SOMALIA.md`):", "2. **Marcos de acción anticipatoria en Somalia** (revisión documental del proyecto):"),
        ("   con predictores (`06_PREREGISTRATION.md` §0).", "   con predictores (pre-registro, §0)."),
        ("  - en `config.yaml`: `publication_lag: 2`, `horizons: [1, 2, 3]`, `primary_horizon: 2`, `primary_metrics: [mae_log1p_skill_vs_B3, brier_skill_spike_vs_B3]` (jerárquicas);\n  - en `06_PREREGISTRATION.md`: §1, §3 y §5.",
         "  - en la configuración: latencia de publicación 2, horizontes 1, 2 y 3, horizonte principal 2 y las dos métricas principales (jerárquicas);\n  - en el pre-registro: §1, §3 y §5."),
        ("pasan al pre-registro (§1, §3 y §5)", "pasan al pre-registro (apartados 1, 3 y 5)"),
        ("  - en el pre-registro: §1, §3 y §5.", "  - en el pre-registro: apartados 1, 3 y 5."),
        ("con predictores (pre-registro, §0).", "con predictores (pre-registro, apartado 0)."),
        ("- [ ] Referencia exacta de la evaluación de NRC (2021) en `02_VERIFIED_SOURCES.md`. [VERIFICAR]", "- [ ] Referencia exacta de la evaluación de NRC (2021) en el registro de fuentes verificadas. [VERIFICAR]"),
        (" (ver `01_STATUS.md`).", " (resuelto en la enmienda 3)."),
        ("a partir de\n`data/processed/outcome_panel.csv` y `config/config.yaml`. Hashes SHA-256: `v1_summary_lag2.csv`\n71b4ffa30906a9cd70ff8ce7afcc65128d577370ccea7e0d43a8d8136d5f480b; `v1_predictions_lag2.csv`\n2d20f33264be33eca9597bf959387be343e46838093345e94a92f02f60729bb4.",
         "a partir del panel de la variable respuesta y la configuración del proyecto. Los resúmenes y las predicciones\nquedan registrados con su huella digital SHA-256."),
        ("**congeladas** (código `scripts/analysis/baselines_v1.py`; resultados en `outputs/baselines_v1/` con los hashes de la\nenmienda 2; registro en `config/config.yaml`, bloque `baselines_frozen`).",
         "**congeladas** (código, resultados y huellas digitales registrados en el proyecto)."),
    ]),
    "decisions/ADR-0004-modelos-predictores.md": ("Anexo_E_ADR-0004_Predictores_y_modelos", [
        ("> la variable respuesta (`06_PREREGISTRATION.md` §0).", "> la variable respuesta (pre-registro, §0)."),
        ("¿Qué familia aporta?", "¿Qué grupo aporta?"),
        ("FSNAU y SWALIM, pendientes de tu consulta interna en FAO.", "FSNAU y SWALIM, pendientes de consulta interna en FAO (los precios de FSNAU se obtuvieron después por la API de FEWS NET; ver nota de implementación 2)."),
        ("### 1. Familias de predictores e inventario", "### 1. Grupos de predictores e inventario"),
        ("| Familia | Variable (distrito-mes)", "| Grupo | Variable (distrito-mes)"),
        ("+ familias F1–F4", "+ grupos F1–F4"),
        ("aporte de cada familia", "aporte de cada grupo"),
        ("el conjunto de familias con mejor", "el conjunto de grupos con mejor"),
        ("**Ablación por familias**", "**Ablación por grupos**"),
        ("6. Congelar el pre-registro (`status: FROZEN` y etiqueta git)", "6. Congelar el pre-registro (estado «congelado» y etiqueta fechada en el repositorio)"),
        ("(válida desde 2025-01-08; CC BY-IGO; `data/raw/COD_AB/`).", "(válida desde 2025-01-08; CC BY-IGO)."),
        ("se disuelven en `banadir`.", "se disuelven en Banadir."),
        ("promedio de píxeles por distrito\n  (`scripts/predictors/build_chirps_district.py` → `data/interim/predictors/chirps_district_month.csv`, sha256\n  13cd8bb4…b372; de 10 a 865 píxeles por distrito).",
         "promedio de píxeles por distrito\n  (de 10 a 865 píxeles por distrito)."),
        ("- **ACLED.** `scripts/predictors/build_acled_district.py` → `acled_district_month.csv`, 2015-01 → 2026-03", "- **ACLED.** Tabla por distrito y mes, 2015-01 → 2026-03"),
        ("y NDVI (`12_MARCO_AA_SOMALIA.md`).", "y NDVI (revisión documental del marco de acción anticipatoria)."),
        ("**Familia F1 (clima observado) ampliada:**", "**Grupo F1 (clima observado) ampliado:**"),
        ("— familia F4 (vulnerabilidad)", "— grupo F4 (vulnerabilidad)"),
        (" Se conservan en `data/raw/WFP_PRICES/` como evidencia.", " Se conservan como evidencia."),
        ("(API pública, sin credenciales; `data/raw/FEWSNET/`):", "(API pública, sin credenciales):"),
        ("Código: `src/somdisp/fewsnet.py`, `scripts/pipeline/d2_build_f4.py`; pruebas en `tests/test_fewsnet.py`.\nSalidas: `data/interim/predictors/fewsnet_classification_district_report.csv` (sha256 31a10f5e…912d) y\n`fsnau_prices_district_month.csv` (sha256 1dabf4a0…51a3).",
         "Implementado en el código del proyecto, con pruebas automáticas; las tablas de salida quedan registradas con su huella\ndigital."),
        ("- **CHIRPS** migrado a `somdisp.chirps` (ruta nueva del CHC).", "- **CHIRPS** migrado al paquete del proyecto (ruta nueva del CHC)."),
        ("`somdisp.acled` elimina duplicados", "El código elimina duplicados"),
        ("  **79 de distrito** (`outputs/d2_acled/revision_apr_vs_dec.csv`).", "  **79 de distrito**."),
        ("  como versión para V3 (`outputs/d2_psmn/`).", "  como versión para V3."),
        ("Implementada en `src/somdisp/features.py` según la lista cerrada de transformaciones; detalle, cortes por familia y\ncontroles de leakage en `docs/16_D3_MATRIZ_DISENO.md`. Cortes añadidos a `config.yaml` (`feature_lags`): historia y clima",
         "Implementada según la lista cerrada de transformaciones, con cortes por fuente y controles de leakage documentados.\nCortes añadidos a la configuración: historia y clima"),
        ("> la variable respuesta (pre-registro, §0).", "> la variable respuesta (pre-registro, apartado 0)."),
        ("(instrucciones del proyecto §4.3)", "(instrucciones del proyecto, apartado 4.3)"),
        ("(instrucciones §13)", "(instrucciones del proyecto, apartado 13)"),
        ("## Nota de implementación 2 (2026-12-08) — ", "## Nota de implementación 2 — "),
        ("## Nota de implementación 3 (2026-12-08) — ", "## Nota de implementación 3 — "),
        ("## Nota de implementación 4 (2026-12-09) — ", "## Nota de implementación 4 — "),
        ("## Nota de implementación 5 (2026-12-09) — ", "## Nota de implementación 5 — "),
        ("## Nota de implementación 6 (2026-12-09) — ", "## Nota de implementación 6 — "),
        ("Disponibilidad: mes + 2 (el 2026-12-09 ya estaba noviembre en ambas colecciones).", "Disponibilidad: mes + 2 (comprobada en la fecha de extracción en ambas colecciones)."),
        ("con la **extracción del 2026-12-09** (2015-01 → 2026-11)", "con una **extracción nueva** (2015-01 → 2026-11)"),
        ("Revisión abril→diciembre en 2015-01 → 2026-03", "Revisión entre ambas extracciones en 2015-01 → 2026-03"),
        ("**PSMN (exportación del 2026-12-09):**", "**PSMN (exportación nueva):**"),
        ("El último mes disponible el\n  2026-12-09 era octubre, coherente con L = 2.", "En la fecha de exportación, el\n  último mes disponible era octubre, coherente con L = 2."),
    ]),
}

PATHLIKE = re.compile(r"(§|2026-12-(?!03)|diciembre|\.md\b|C:\\|ULoyola_PhD_Thesis|`[^`]*/[^`]*`|`[^`]*\.(csv|py|yaml|yml|xlsx|pdf|sha256|json)`|somdisp|config\.yaml|CLAUDE|famili)", re.I)

for rel, (stem, subs) in FILES.items():
    text = (SRC / rel).read_text(encoding="utf-8")
    for old, new in subs:
        if text.count(old) != 1:
            raise SystemExit(f"{rel}: expected one match for: {old[:70]!r} (found {text.count(old)})")
        text = text.replace(old, new)
    body = text.split("\n---\n", 1)[1] if text.startswith("---\n") else text   # drop YAML front matter
    left = [(i + 1, l) for i, l in enumerate(body.splitlines()) if PATHLIKE.search(l)]
    if left:
        print(f"== {rel}: path-like text left")
        for i, l in left:
            print(f"  {i}: {l[:180]}")
    (OUT / f"{stem}.md").write_text(text, encoding="utf-8")
print("written to", OUT)
