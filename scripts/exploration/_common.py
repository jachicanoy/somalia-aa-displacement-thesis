"""Shared helpers for the raw-data exploration scripts (Step 0: data audit).

Every script in ``scripts/exploration/`` imports this module so that paths,
the output folder and the Excel-reading logic are defined in a single place.

Design rules (see CLAUDE.md):
* ``data/raw`` is READ-ONLY: these scripts only read from it.
* Outputs (CSV tables, PNG figures, logs) go to ``outputs/exploration/``.
* No modelling happens here: this is descriptive auditing of what each file
  contains, so that design decisions (outcome, unit, period) can be taken
  with evidence and recorded as ADRs.
"""
from __future__ import annotations

import hashlib
import re
import warnings
from pathlib import Path

import pandas as pd

# openpyxl warns about data-validation / header-footer extensions in the IOM
# workbooks; these warnings are harmless for read-only access.
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]          # repository root
RAW = ROOT / "data" / "raw"                          # read-only inputs
OUT = ROOT / "outputs" / "exploration"               # all audit outputs
OUT.mkdir(parents=True, exist_ok=True)


def rel(p: Path) -> str:
    """Path relative to the repository root, with forward slashes."""
    return p.relative_to(ROOT).as_posix()


def sha256(path: Path, chunk: int = 1 << 20) -> str:
    """SHA-256 of a file (same algorithm as scripts/hash_data.py)."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def raw_files() -> list[Path]:
    """All raw data files, excluding placeholders and Office lock files."""
    return sorted(
        p for p in RAW.rglob("*")
        if p.is_file() and p.name != ".gitkeep" and not p.name.startswith("~$")
    )


# --------------------------------------------------------------------------
# Instrument classification
# --------------------------------------------------------------------------
# IOM DTM Somalia has used several *different* data-collection instruments.
# Each one measures a different concept (stock vs. new arrivals vs. transit
# flows), so files must be grouped by instrument, never by year.
# The rules below are based on file names and are checked against the
# content (sheet names / columns) in 02_dtm_schemas.py.
INSTRUMENT_RULES: list[tuple[str, str]] = [
    (r"Flow Monitoring|FMR", "DTM_FMR"),                       # flow monitoring points
    (r"ETT_BayDroughts", "DTM_ETT_BAY"),                       # ETT, Bay region only
    (r"ETT_GedoDroughts", "DTM_ETT_GEDO"),                     # ETT, Gedo region only
    (r"ETT_SOM_Tracker", "DTM_ETT_NATIONAL"),                  # ETT, national scale
    (r"Baseline2|Baseline Assessment", "DTM_BASELINE_B2"),     # baseline assessments
    (r"IOM SOM DTM Dataset Sep2020", "DTM_BASELINE_B2"),       # sheet 'MT | B2 | Public'
    (r"IOM SOM DTM Dataset Round", "DTM_MT_ROUNDS_2016_17"),   # mobility-tracking rounds
    (r"prmn", "UNHCR_PRMN"),                                   # UNHCR PRMN (HDX)
    (r"ACLED", "ACLED"),
    (r"CHIRPS", "CHIRPS_DERIVED"),
]


def classify(path: Path) -> str:
    """Return the instrument family of a raw file (or 'UNCLASSIFIED')."""
    for pattern, label in INSTRUMENT_RULES:
        if re.search(pattern, path.name, flags=re.IGNORECASE):
            return label
    return "UNCLASSIFIED"


# --------------------------------------------------------------------------
# Excel helpers
# --------------------------------------------------------------------------
def detect_header_row(df_head: pd.DataFrame) -> int:
    """Guess the header row of a sheet read with ``header=None``.

    IOM workbooks sometimes have title rows above the real header. We pick,
    among the first rows, the one with the most non-empty *text* cells.
    """
    best_row, best_score = 0, -1
    for i in range(min(len(df_head), 15)):
        row = df_head.iloc[i]
        score = sum(isinstance(v, str) and v.strip() != "" for v in row)
        if score > best_score:
            best_row, best_score = i, score
    return best_row


def read_sheet(path: Path, sheet: str, nrows: int | None = None) -> pd.DataFrame:
    """Read one sheet with an automatically detected header row.

    Column names are stripped of surrounding whitespace and line breaks,
    because the same field is often spelled slightly differently between
    rounds (e.g. trailing spaces).
    """
    head = pd.read_excel(path, sheet_name=sheet, header=None, nrows=15)
    hdr = detect_header_row(head)
    df = pd.read_excel(path, sheet_name=sheet, header=hdr, nrows=nrows)
    df.columns = [re.sub(r"\s+", " ", str(c)).strip() for c in df.columns]
    return df


def main_data_sheet(path: Path) -> str:
    """Name of the sheet that holds the record-level data.

    Heuristic: the sheet with the largest (rows x columns) footprint,
    ignoring obvious metadata sheets (README, methodology, contacts...).
    """
    import openpyxl

    skip = re.compile(r"read ?me|method|contact|dictionary|collection|key pop|figures|source",
                      re.IGNORECASE)
    wb = openpyxl.load_workbook(path, read_only=True)
    best, best_size = wb.sheetnames[0], -1
    for ws in wb.worksheets:
        if skip.search(ws.title):
            continue
        size = (ws.max_row or 0) * (ws.max_column or 0)
        if size > best_size:
            best, best_size = ws.title, size
    wb.close()
    return best


def find_cols(columns, *patterns: str) -> list[str]:
    """Columns whose name matches ANY of the regex patterns (case-insensitive)."""
    return [c for c in columns if any(re.search(p, c, re.IGNORECASE) for p in patterns)]


# --------------------------------------------------------------------------
# Date helpers
# --------------------------------------------------------------------------
def parse_mixed_dates(s: pd.Series) -> pd.Series:
    """Parse a column that mixes Excel datetimes, ISO strings ('2023-01-24'),
    'dd-Mon-yy' strings ('20-Oct-22') and HXL hashtag rows ('#date+occurred').

    HXL tags and anything unparsable become NaT. NOTE: cells that Excel itself
    stored as datetimes may have day/month swapped by the data producer; this
    cannot be detected cell by cell, so callers should use a robust summary
    (e.g. the median date of a collection round) rather than single values.
    """
    def one(v):
        if pd.isna(v):
            return pd.NaT
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("#"):
                return pd.NaT                                   # HXL tag row
            for fmt in ("%Y-%m-%d", "%d-%b-%y", "%d/%m/%Y", "%d %b %Y"):
                try:
                    return pd.to_datetime(v, format=fmt)
                except ValueError:
                    continue
            return pd.NaT
        return pd.to_datetime(v, errors="coerce")
    return s.map(one)
