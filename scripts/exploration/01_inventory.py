"""Step 01 - Inventory of every file in data/raw.

Purpose
-------
Produce a complete, hash-stamped list of the raw files, classified by the
*data-collection instrument* that produced them (not by year). This is the
first piece of evidence for the data audit: it tells us what we actually
have before any design decision is taken.

Outputs
-------
outputs/exploration/01_inventory_files.csv   one row per file
outputs/exploration/01_inventory_sheets.csv  one row per Excel sheet

Run
---
python scripts/exploration/01_inventory.py
"""
from __future__ import annotations

import openpyxl
import pandas as pd

from _common import OUT, classify, raw_files, rel, sha256


def main() -> None:
    file_rows, sheet_rows = [], []

    for path in raw_files():
        # --- file-level metadata -------------------------------------------
        file_rows.append({
            "path": rel(path),
            "folder": path.parent.name,                  # year/source folder as delivered
            "instrument": classify(path),                # instrument family (see _common)
            "extension": path.suffix.lower(),
            "size_mb": round(path.stat().st_size / 1e6, 3),
            "sha256_12": sha256(path)[:12],              # short hash, full one goes to MANIFEST
        })

        # --- sheet-level metadata (Excel only) ------------------------------
        # read_only=True streams the file; max_row/max_column are the
        # *declared* dimensions, which may include empty trailing rows.
        if path.suffix.lower() == ".xlsx":
            wb = openpyxl.load_workbook(path, read_only=True)
            for ws in wb.worksheets:
                sheet_rows.append({
                    "path": rel(path),
                    "instrument": classify(path),
                    "sheet": ws.title,
                    "declared_rows": ws.max_row,
                    "declared_cols": ws.max_column,
                })
            wb.close()

    files = pd.DataFrame(file_rows)
    sheets = pd.DataFrame(sheet_rows)
    files.to_csv(OUT / "01_inventory_files.csv", index=False)
    sheets.to_csv(OUT / "01_inventory_sheets.csv", index=False)

    # --- console summary ----------------------------------------------------
    print(f"{len(files)} raw files, {files.size_mb.sum():.1f} MB")
    print(files.groupby("instrument").agg(n_files=("path", "size"),
                                          size_mb=("size_mb", "sum")).round(1))
    unclassified = files[files.instrument == "UNCLASSIFIED"]
    if len(unclassified):
        print("\nUNCLASSIFIED files (check naming rules):")
        print(unclassified.path.to_string(index=False))


if __name__ == "__main__":
    main()
