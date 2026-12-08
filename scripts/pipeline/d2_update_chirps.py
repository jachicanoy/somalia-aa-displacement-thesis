"""D2 - Update the CHIRPS district table with new months and check that the migrated code reproduces old months.

Steps
1. Regression: recompute two months already in data/interim/predictors/chirps_district_month.csv (one recent,
   one old) and compare. Small differences are possible only if the Climate Hazards Center reprocessed a file
   (its Last-Modified date tells); they are reported, never silently overwritten.
2. Append every month after the last one in the table up to the latest published file, with its metadata.

Run: python scripts/pipeline/d2_update_chirps.py [--check 2026-08 2018-01]
"""
from __future__ import annotations  # modern type hints on Python 3.10

import argparse  # command-line options
import sys  # import path handling
from pathlib import Path  # file paths

import geopandas as gpd  # district layer
import numpy as np  # numerical comparisons
import pandas as pd  # tabular data

ROOT = Path(__file__).resolve().parents[2]  # repository root
sys.path.insert(0, str(ROOT / "src"))  # import somdisp without installing it

from somdisp.chirps import district_means, fetch, latest_available  # noqa: E402  CHIRPS functions
from somdisp.config import INTERIM  # noqa: E402  interim folder

TABLE = INTERIM / "predictors" / "chirps_district_month.csv"  # district x month precipitation
META = INTERIM / "predictors" / "chirps_file_metadata.csv"  # one row per downloaded file
LAYER = INTERIM / "predictors" / "district_geometry.gpkg"  # frozen district polygons (COD-AB v03)


def main() -> None:  # regression check, then append
    ap = argparse.ArgumentParser()  # options
    ap.add_argument("--check", nargs="*", default=["2026-08", "2018-01"])  # months to recompute
    a = ap.parse_args()  # parse
    layer = gpd.read_file(LAYER)  # 76 districts (2 with a parent)
    tab = pd.read_csv(TABLE)  # current table
    meta = pd.read_csv(META)  # current metadata

    for m in a.check:  # 1. regression on existing months
        f = fetch(m)  # download again
        new = district_means(f["tif"], layer).set_index("district")  # recompute
        old = tab[tab["month"] == m].set_index("district").reindex(new.index)  # stored values
        d = np.nanmax(np.abs(new["precip_mm"] - old["precip_mm"]))  # largest difference
        lm_old = meta.loc[meta["month"] == m, "last_modified"].iloc[0]  # Last-Modified in October
        print(f"[check] {m}: max |diff| = {d:.6f} mm; pixels equal = {new['n_pixels'].equals(old['n_pixels'])}; "
              f"Last-Modified then {lm_old} / now {f['last_modified']}")  # report

    last = tab["month"].max()  # last month in the table
    end = latest_available()  # newest file on the server
    months = [str(p) for p in pd.period_range(pd.Period(last, "M") + 1, end, freq="M")]  # months to add
    rows, metas = [], []  # new rows
    for m in months:  # 2. append new months
        f = fetch(m)  # download
        r = district_means(f["tif"], layer)  # district means
        r.insert(1, "month", m)  # month column after district
        rows.append(r)  # collect
        metas.append({k: f[k] for k in ("month", "url", "last_modified", "bytes", "sha256")})  # metadata
        print(f"[add] {m}: Last-Modified {f['last_modified']}")  # report
    if rows:  # something to append
        tab = pd.concat([tab, *rows], ignore_index=True).sort_values(["district", "month"])  # same order as before
        tab.to_csv(TABLE, index=False)  # overwrite the interim table (raw data untouched)
        pd.concat([meta, pd.DataFrame(metas)], ignore_index=True).to_csv(META, index=False)  # metadata
    print(f"table now {tab['month'].min()}..{tab['month'].max()}, {len(tab)} rows")  # final range


if __name__ == "__main__":  # run as a script
    main()  # go
