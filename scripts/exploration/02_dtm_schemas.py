"""Step 02 - Schemas and methodology notes of every IOM DTM workbook.

Purpose
-------
For each DTM file we need to know (i) which sheet holds the record-level
data, (ii) its real column names and number of records, and (iii) what the
producer (IOM DTM) says about the methodology. Without this, files that look
similar (same year, same organisation) could be concatenated even though
they measure different things (CLAUDE.md, rule 4).

Outputs
-------
outputs/exploration/02_dtm_main_sheets.csv   file -> main sheet, n records, n columns
outputs/exploration/02_dtm_columns.csv       long table: file x column (+ non-null share)
outputs/exploration/02_dtm_methodology.txt   verbatim text of README / Methodology sheets
outputs/exploration/02_duplicate_files.csv   files with identical content (same SHA-256)

Run
---
python scripts/exploration/02_dtm_schemas.py
"""
from __future__ import annotations

import re

import openpyxl
import pandas as pd

from _common import OUT, classify, main_data_sheet, raw_files, read_sheet, rel, sha256

# Sheets whose free text documents the methodology (copied verbatim).
DOC_SHEETS = re.compile(r"read ?me|method", re.IGNORECASE)


def dump_doc_sheets(path, fh) -> None:
    """Write the text content of README/Methodology sheets to an open file."""
    wb = openpyxl.load_workbook(path, read_only=True)
    for ws in wb.worksheets:
        if not DOC_SHEETS.search(ws.title):
            continue
        fh.write(f"\n===== {rel(path)} :: {ws.title}\n")
        for row in ws.iter_rows(values_only=True):
            cells = [str(c).strip() for c in row if c not in (None, "")]
            if cells:
                fh.write(" | ".join(cells) + "\n")
    wb.close()


def main() -> None:
    dtm_files = [p for p in raw_files() if classify(p).startswith("DTM")]
    main_rows, col_rows, hashes = [], [], []

    with open(OUT / "02_dtm_methodology.txt", "w", encoding="utf-8") as doc_fh:
        for path in dtm_files:
            hashes.append({"path": rel(path), "sha256": sha256(path)})
            sheet = main_data_sheet(path)
            df = read_sheet(path, sheet)
            # Drop fully empty rows: declared sheet sizes often include
            # thousands of blank formatted rows.
            df = df.dropna(how="all")
            main_rows.append({
                "path": rel(path), "instrument": classify(path), "main_sheet": sheet,
                "n_records": len(df), "n_columns": df.shape[1],
            })
            for c in df.columns:
                col_rows.append({
                    "path": rel(path), "instrument": classify(path), "column": c,
                    "non_null_share": round(df[c].notna().mean(), 3),
                })
            dump_doc_sheets(path, doc_fh)

    pd.DataFrame(main_rows).to_csv(OUT / "02_dtm_main_sheets.csv", index=False)
    pd.DataFrame(col_rows).to_csv(OUT / "02_dtm_columns.csv", index=False)

    # Identical files (same hash) must not be counted twice when building series.
    h = pd.DataFrame(hashes)
    dup = h[h.duplicated("sha256", keep=False)].sort_values("sha256")
    dup.to_csv(OUT / "02_duplicate_files.csv", index=False)

    print(pd.DataFrame(main_rows).to_string(index=False))
    print(f"\nIdentical files: {len(dup)}")
    if len(dup):
        print(dup.to_string(index=False))


if __name__ == "__main__":
    main()
