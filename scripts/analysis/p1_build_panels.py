"""P1 - Step A: build harmonised monthly panels for the instrument comparison.

Article P1 (docs/articulos/P1_plan_articulo_medicion.md) compares two instruments
that record internal displacement ARRIVALS in Somalia:

* UNHCR PRMN/PSMN (Power BI export, frozen version sha256 3fc549ce...): flows by
  week/month, departure and ARRIVAL district, reason.
* IOM DTM Emergency Trends Tracking (ETT): weekly new arrivals per settlement with the
  reason of the majority, aggregated here to ARRIVAL district x month.
  - ETT national (Oct-2023 ->), latest release per campaign (w46 superseded by w51).
  - ETT Bay (Sep-2022 .. May-2023), ETT tool only (CCCM NAT rows excluded).

Harmonisation rules (documented, applied identically to both instruments):
1. Month = calendar month of the PRMN 'Month End' / of the ETT assessment date
   (ETT Bay: median date of the collection round, see _common.parse_mixed_dates).
2. District names are normalised (lower case, ascii, letters only) and mapped through
   CROSSWALK; the 17 Banadir sub-districts of the DTM are aggregated to 'banadir',
   which is how PRMN (and ACLED) record Mogadishu.
3. Reasons are grouped into drought / flood / conflict / other.
4. Only records with a positive count exist in both sources (no zeros recorded):
   absent cells stay absent here; the zero rule is applied in Step B.

Outputs (git-ignored, data/interim/p1/):
  prmn_arrivals_district_month.csv      district, month, reason_grp, individuals
  ett_national_district_month.csv       district, month, reason_grp, arrivals
  ett_bay_district_month.csv            district, month, arrivals
  name_crosswalk_report.csv             raw name -> harmonised key, per source

Run: python scripts/analysis/p1_build_panels.py
"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "exploration"))
from _common import RAW, classify, main_data_sheet, parse_mixed_dates, raw_files, read_sheet  # noqa: E402

OUT = ROOT / "data" / "interim" / "p1"
OUT.mkdir(parents=True, exist_ok=True)

PRMN = RAW / "UNHCR_PRMN" / "powerbi_2026-09" / "UNHCR-PRMN-Displacement-Dataset.xlsx"
ETT_NATIONAL_LATEST = [  # one release per campaign (w46 is superseded by w51, identical records)
    "2024/IOM_DTM_ETT_SOM_Tracker_sinceOct2023_2024_w8.xlsx",
    "2024/IOM_DTM_ETT_SOM_Tracker_sinceApr2024_R40.xlsx",
    "2025/IOM_DTM_ETT_SOM_Tracker_sinceFeb2025_w51.xlsx",
    "2026/IOM_DTM_ETT_SOM_Tracker_sinceJune2026_w14.xlsx",
]

# Spelling variants between sources -> one key (normalised form on the left).
# Extended after inspecting name_crosswalk_report.csv; every entry is a pure spelling
# variant of the same district, never a merge of two districts.
CROSSWALK = {
    "kismaayo": "kismayo",
    "baydhaba": "baidoa",          # Somali name of Baidoa (ETT Bay files)
    "lasqoray": "laasqoray",
    "hargeisa": "hargeysa",
    "beletweyne": "beletweyne", "beledweyne": "beletweyne", "beletweyn": "beletweyne",
    "buaale": "buaale", "bualle": "buaale",
    "dhuusamarreeb": "dhuusamarreeb", "dhusamareb": "dhuusamarreeb",
    "qansaxdheere": "qansaxdheere",
    "bulobuurto": "buloburto", "buloburte": "buloburto", "bulaburde": "buloburto",
}


def norm(name) -> str:
    """Lower-case ascii letters only ('Belet Weyne' -> 'beletweyne')."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def key(name) -> str:
    k = norm(name)
    return CROSSWALK.get(k, k)


def reason_group(r) -> str:
    r = str(r).lower()
    if "drought" in r:
        return "drought"
    if "flood" in r:
        return "flood"
    if "conflict" in r or "insecurity" in r:
        return "conflict"
    return "other"


def build_prmn() -> pd.DataFrame:
    df = read_sheet(PRMN, "GitHub_XLSX_Dataset_PRMN_202609").dropna(how="all")
    df = df[df["CurrentMapDistrict"].notna() & (df["CurrentMapDistrict"].astype(str).str.strip() != "0")]
    df["month"] = pd.to_datetime(df["Month End"], errors="coerce").dt.to_period("M").astype(str)
    df["district"] = df["CurrentMapDistrict"].map(key)
    df["reason_grp"] = df["Reason"].map(reason_group)
    names = df[["CurrentMapDistrict", "district"]].drop_duplicates().assign(source="prmn")
    out = df.groupby(["district", "month", "reason_grp"], as_index=False)["TotalIndividuals"].sum()
    return out.rename(columns={"TotalIndividuals": "individuals"}), names.rename(columns={"CurrentMapDistrict": "raw_name"})


def build_ett_national() -> pd.DataFrame:
    frames = []
    for rel_path in ETT_NATIONAL_LATEST:
        d = read_sheet(RAW / rel_path, "Full dataset by assessment").dropna(how="all")
        d = d.rename(columns={"Location ID": "Settlement ID"})
        frames.append(d[["Date of Assessment", "Region Name", "District Name", "Settlement ID",
                         "Reason of Displacement", "Total new arrivals since last week"]])
    d = pd.concat(frames, ignore_index=True)
    d["Date of Assessment"] = pd.to_datetime(d["Date of Assessment"], errors="coerce")
    d = d.drop_duplicates(["Settlement ID", "Date of Assessment"])           # cross-release duplicates
    d["month"] = d["Date of Assessment"].dt.to_period("M").astype(str)
    # Banadir sub-districts -> 'banadir' (PRMN records Mogadishu as one district)
    is_banadir = d["Region Name"].map(norm) == "banadir"
    d["district"] = d["District Name"].map(key).where(~is_banadir, "banadir")
    d["reason_grp"] = d["Reason of Displacement"].map(reason_group)
    d["arrivals"] = pd.to_numeric(d["Total new arrivals since last week"], errors="coerce")
    names = d[["District Name", "district"]].drop_duplicates().assign(source="ett_national")
    out = d.groupby(["district", "month", "reason_grp"], as_index=False)["arrivals"].sum()
    return out, names.rename(columns={"District Name": "raw_name"})


def build_ett_bay() -> pd.DataFrame:
    frames = []
    for p in raw_files():
        if classify(p) != "DTM_ETT_BAY":
            continue
        b = read_sheet(p, main_data_sheet(p)).dropna(how="all")
        b = b[b["Round"].astype(str).str.startswith("ETT")]                  # ETT tool only
        b["date"] = parse_mixed_dates(b["Data_collection"])
        frames.append(b[["Round", "District", "Location", "date", "New arrivals"]])
    b = pd.concat(frames).drop_duplicates(["Round", "District", "Location"])
    b["month"] = b["Round"].map(b.groupby("Round")["date"].median()).dt.to_period("M").astype(str)
    b["district"] = b["District"].map(key)
    names = b[["District", "district"]].drop_duplicates().assign(source="ett_bay")
    out = b.groupby(["district", "month"], as_index=False)["New arrivals"].sum()
    return out.rename(columns={"New arrivals": "arrivals"}), names.rename(columns={"District": "raw_name"})


def main() -> None:
    prmn, n1 = build_prmn()
    ett, n2 = build_ett_national()
    bay, n3 = build_ett_bay()
    prmn.to_csv(OUT / "prmn_arrivals_district_month.csv", index=False)
    ett.to_csv(OUT / "ett_national_district_month.csv", index=False)
    bay.to_csv(OUT / "ett_bay_district_month.csv", index=False)
    names = pd.concat([n1, n2, n3])
    prmn_keys = set(prmn["district"])
    names["matches_prmn_key"] = names["district"].isin(prmn_keys)
    names.sort_values(["source", "district"]).to_csv(OUT / "name_crosswalk_report.csv", index=False)
    unmatched = names[(names.source != "prmn") & ~names.matches_prmn_key]
    print(f"PRMN rows {len(prmn)}, ETT national rows {len(ett)}, ETT Bay rows {len(bay)}")
    print("DTM district names without a PRMN key:\n", unmatched.to_string(index=False))


if __name__ == "__main__":
    main()
