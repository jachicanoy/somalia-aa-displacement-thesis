"""Step 07 - Spatial keys: can the sources be joined at district level?

Purpose
-------
The outcome (DTM) and the predictors (ACLED, climate) must share a spatial
unit. Each source uses its own district list and naming:
  * DTM ETT national : OCHA District Pcode + DTM district names (incl. Banadir sub-districts)
  * DTM Baseline R3  : OCHA District Pcode + DTM District Pcode
  * DTM MT 2017      : 'Admin 2 pcode' (SOMxxxx, OCHA style)
  * ACLED            : admin2 NAMES only (no pcode in this extract)
  * CHIRPS (derived) : admin1 names only
This script measures how many districts match by code and by name, which
tells us how much crosswalk work (and which ADR) is needed.

Outputs
-------
outputs/exploration/07_district_keys.csv     union of district names/codes by source
outputs/exploration/07_name_matching.csv     ETT districts vs ACLED admin2 names

Run
---
python scripts/exploration/07_spatial_keys.py
"""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

from _common import OUT, RAW, read_sheet


def norm(name: str) -> str:
    """Normalise a place name for loose matching: lower case, no accents,
    no apostrophes/spaces/hyphens (e.g. "Bu'Aale" -> "buaale")."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def main() -> None:
    # --- DTM ETT national (latest releases) ---------------------------------
    ett = pd.concat([
        read_sheet(RAW / f, "Full dataset by assessment")[["District Name", "OCHA District Pcode"]]
        for f in ["2024/IOM_DTM_ETT_SOM_Tracker_sinceOct2023_2024_w8.xlsx",
                  "2024/IOM_DTM_ETT_SOM_Tracker_sinceApr2024_R40.xlsx",
                  "2025/IOM_DTM_ETT_SOM_Tracker_sinceFeb2025_w51.xlsx",
                  "2026/IOM_DTM_ETT_SOM_Tracker_sinceJune2026_w14.xlsx"]
    ]).dropna().drop_duplicates()

    # --- DTM Baseline R3 (most complete district list of DTM) ---------------
    b2 = read_sheet(RAW / "2024/Somalia Baseline Assessment Dataset_ Round 3 (February - September 2024)_0.xlsx",
                    "Somalia B2_R3 Dataset")[["M-0304: District name", "District Pcode", "OCHA District Pcode"]]
    b2 = b2.dropna().drop_duplicates()

    # --- ACLED admin2 names (Somalia only) -----------------------------------
    acled = pd.read_csv(RAW / "ACLED" / "ACLED Data_2026-04-28.csv", usecols=["country", "admin2"])
    acled = acled[acled.country == "Somalia"]["admin2"].dropna().unique()

    keys = {
        "ett_district_names": ett["District Name"].nunique(),
        "ett_ocha_pcodes": ett["OCHA District Pcode"].nunique(),
        "b2_dtm_district_names": b2["M-0304: District name"].nunique(),
        "b2_dtm_district_pcodes": b2["District Pcode"].nunique(),
        "b2_ocha_district_pcodes": b2["OCHA District Pcode"].nunique(),
        "acled_admin2_names": len(acled),
    }
    print(pd.Series(keys).to_string())

    # Several DTM districts can map to ONE OCHA pcode (e.g. Banadir sub-districts):
    many = b2.groupby("OCHA District Pcode")["District Pcode"].nunique()
    print(f"\nOCHA pcodes that group >1 DTM district: {int((many > 1).sum())}")
    print(b2[b2["OCHA District Pcode"].isin(many[many > 1].index)]
          .sort_values("OCHA District Pcode").head(30).to_string(index=False))

    # Name matching ETT -> ACLED
    acled_norm = {norm(a): a for a in acled}
    m = ett[["District Name"]].drop_duplicates().copy()
    m["acled_match"] = m["District Name"].map(lambda n: acled_norm.get(norm(n)))
    m.to_csv(OUT / "07_name_matching.csv", index=False)
    print(f"\nETT district names matched to an ACLED admin2 name: "
          f"{m.acled_match.notna().sum()} / {len(m)}")
    print("Unmatched:", ", ".join(m[m.acled_match.isna()]["District Name"]))

    pd.Series(keys).to_csv(OUT / "07_district_keys.csv", header=["n"])


if __name__ == "__main__":
    main()
